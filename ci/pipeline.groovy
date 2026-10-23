// Módulo reutilizable del pipeline de Artweb.
// El Jenkinsfile lo carga con `load` y usa las mismas funciones para cada microservicio,
// así agregar un servicio nuevo es solo agregarlo a la lista del Jenkinsfile.

// ---------- Ejecución paralela ----------

// Ejecuta el mismo cuerpo para cada servicio, todos en paralelo
def enParalelo(List servicios, Closure cuerpo) {
    parallel ramasPorServicio(servicios, '', cuerpo)
}

// Arma las ramas paralelas (una por servicio) para combinarlas con otras
def ramasPorServicio(List servicios, String prefijo, Closure cuerpo) {
    def ramas = [:]
    for (s in servicios) {
        def svc = s
        ramas["${prefijo}${svc}".trim()] = { cuerpo(svc) }
    }
    return ramas
}

// ---------- Cache ----------

// Reutiliza el entorno virtual del build anterior si las dependencias no cambiaron.
// La "firma" es el contenido de los requirements; si cambia, se reconstruye el entorno.
def prepararEntorno(String svc) {
    dir("services/${svc}") {
        def firma = readFile('requirements.txt') + readFile('../../ci/requirements-ci.txt')
        def marca = '.venv-ci/.firma-cache'
        if (fileExists(marca) && readFile(marca) == firma) {
            echo "[cache] HIT ${svc}: se reutiliza el entorno virtual, no se instala nada"
            return
        }
        echo "[cache] MISS ${svc}: dependencias nuevas o cambiadas, se instala el entorno"
        bat 'if exist .venv-ci rmdir /s /q .venv-ci'
        bat 'python -m venv .venv-ci'
        bat '.venv-ci\\Scripts\\python -m pip install -q --disable-pip-version-check -r requirements.txt -r ..\\..\\ci\\requirements-ci.txt'
        writeFile file: marca, text: firma
    }
}

// Lo mismo para las herramientas de Node: se reutiliza node_modules si package-lock.json no cambió
def prepararNode() {
    def firma = readFile('package-lock.json')
    def marca = 'node_modules/.firma-cache'
    if (fileExists(marca) && readFile(marca) == firma) {
        echo '[cache] HIT frontend: se reutiliza node_modules'
        return
    }
    echo '[cache] MISS frontend: se instalan las dependencias de npm'
    bat 'npm ci --no-fund --no-audit'
    writeFile file: marca, text: firma
}

// ---------- Etapas ----------

def compilar(String svc) {
    dir("services/${svc}") {
        bat '.venv-ci\\Scripts\\python -m compileall -q -x "\\.venv-ci" .'
    }
}

def lintPython(String svc) {
    dir("services/${svc}") {
        bat '.venv-ci\\Scripts\\python -m flake8 --config ..\\..\\.flake8 .'
    }
}

def lintFrontend() {
    prepararNode()
    bat 'npx eslint frontend'
}

def pruebas(String svc, boolean conCobertura) {
    def cobertura = conCobertura ? '--cov=. --cov-config=..\\..\\.coveragerc --cov-report=term' : ''
    dir("services/${svc}") {
        bat ".venv-ci\\Scripts\\python -m pytest tests -v -p no:warnings ${cobertura} --junitxml=..\\..\\reportes\\${svc}.xml"
    }
}

def seguridad(String svc) {
    dir("services/${svc}") {
        bat '.venv-ci\\Scripts\\python -m bandit -r . -x ".venv-ci,venv,tests" -ll'
    }
}

def limpiarReportes() {
    bat 'if exist reportes rmdir /s /q reportes'
}

def publicarResultados() {
    def t = junit allowEmptyResults: true, skipPublishingChecks: true, testResults: 'reportes/*.xml'
    env.RESUMEN_PRUEBAS = "${t.passCount} pasaron, ${t.failCount} fallaron, ${t.skipCount} omitidas (total ${t.totalCount})"
}

// Entrega continua: paquete versionado de la aplicación, listo para desplegar
def empaquetarRelease() {
    def paquete = "artweb-release-${env.BUILD_NUMBER}.zip"
    writeFile file: 'VERSION.txt', text: "Build: ${env.BUILD_NUMBER}\nRama: ${env.BRANCH_NAME}\nCommit: ${env.GIT_COMMIT}\n"
    bat "if exist artweb-release-*.zip del /q artweb-release-*.zip"
    bat "tar -a -c -f ${paquete} --exclude .venv-ci --exclude venv --exclude tests --exclude __pycache__ " +
        "VERSION.txt docker-compose.yml .env.example services frontend infra"
    archiveArtifacts artifacts: paquete, fingerprint: true
    echo "Paquete de entrega generado: ${paquete}"
}

// ---------- Notificaciones ----------

def esRamaPrincipal() {
    return env.BRANCH_NAME in ['develop', 'main']
}

// Publica el estado del build en el commit de GitHub (aparece como check en el commit y en los PR)
def notificarGitHub(String estado, String descripcion) {
    if (!env.GIT_COMMIT || !env.GIT_URL) {
        echo 'No hay commit para notificar a GitHub'
        return
    }
    env.REPO_GITHUB = env.GIT_URL.replaceAll('^https://github.com/', '').replaceAll('\\.git$', '')
    writeFile file: 'github-status.json',
              text: """{"state": "${estado}", "context": "jenkins/artweb-ci", "description": "${descripcion}", "target_url": "${env.BUILD_URL}"}"""
    withCredentials([usernamePassword(credentialsId: 'github-token', usernameVariable: 'GH_USER', passwordVariable: 'GH_TOKEN')]) {
        def codigo = bat(returnStdout: true, script: '@curl -s -o NUL -w "%%{http_code}" -X POST ' +
            '-H "Authorization: Bearer %GH_TOKEN%" -H "Accept: application/vnd.github+json" ' +
            '-d @github-status.json https://api.github.com/repos/%REPO_GITHUB%/statuses/%GIT_COMMIT%').trim()
        if (codigo == '201') {
            echo "GitHub: estado '${estado}' publicado en el commit ${env.GIT_COMMIT.take(7)}"
        } else {
            echo "Aviso: GitHub respondió ${codigo}. Revisa que el token tenga permiso de 'Commit statuses'."
        }
    }
}

def enviarCorreo() {
    def resultado = currentBuild.currentResult
    def icono = resultado == 'SUCCESS' ? '✅' : '❌'
    try {
        mail to: "${env.NOTIFY_EMAIL}",
             charset: 'UTF-8',
             subject: "${icono} ${resultado}: ${currentBuild.fullDisplayName}",
             body: """Resultado del pipeline: ${resultado}

Rama: ${env.BRANCH_NAME}
Build: #${env.BUILD_NUMBER}
Pruebas: ${env.RESUMEN_PRUEBAS ?: 'no se ejecutaron'}
Duración: ${currentBuild.durationString.replace(' and counting', '')}
Detalle: ${env.BUILD_URL}
"""
    } catch (e) {
        echo "No se pudo enviar el correo: ${e.message}"
    }
}

return this
