// Pipeline CI de Artweb: integración con el repo privado, compilación + pruebas y notificación por correo.
// No hay datos sensibles aquí:
//   - El acceso a GitHub usa la credencial "github-token" configurada en el job.
//   - El destinatario del correo sale de la variable de entorno NOTIFY_EMAIL (Manage Jenkins > System).
//   - El servidor SMTP y su contraseña se configuran en Manage Jenkins > System > E-mail Notification.
//   - Las pruebas usan valores falsos (tests/conftest.py), no los secretos reales del .env.

def SERVICIOS = ['auth_service', 'core_service']

pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {
        stage('1. Integración repo privado') {
            steps {
                checkout scm
                bat 'git log -1 --pretty=format:"Commit: %%h - %%s (%%an)"'
            }
        }

        stage('2. Compilación y pruebas') {
            steps {
                script {
                    for (svc in SERVICIOS) {
                        dir("services/${svc}") {
                            echo "===== ${svc} ====="
                            bat 'python -m venv .venv-ci'
                            bat '.venv-ci\\Scripts\\python -m pip install -q --disable-pip-version-check -r requirements.txt pytest httpx'
                            bat '.venv-ci\\Scripts\\python -m compileall -q -x "\\.venv-ci" .'
                            bat ".venv-ci\\Scripts\\python -m pytest tests -v -p no:warnings --junitxml=..\\..\\reportes\\${svc}.xml"
                        }
                    }
                }
            }
            post {
                always {
                    script {
                        def t = junit allowEmptyResults: true, skipPublishingChecks: true, testResults: 'reportes/*.xml'
                        env.RESUMEN_PRUEBAS = "${t.passCount} pasaron, ${t.failCount} fallaron, ${t.skipCount} omitidas (total ${t.totalCount})"
                    }
                }
            }
        }
    }

    // 3. Notificación por correo (éxito o fallo)
    post {
        success {
            mail to: "${env.NOTIFY_EMAIL}",
                 charset: 'UTF-8',
                 subject: "✅ ÉXITO: ${env.JOB_NAME} #${env.BUILD_NUMBER}",
                 body: """El pipeline terminó correctamente.

Proyecto: ${env.JOB_NAME}
Build: #${env.BUILD_NUMBER}
Pruebas: ${env.RESUMEN_PRUEBAS ?: 'no se ejecutaron'}
Duración: ${currentBuild.durationString.replace(' and counting', '')}
Detalle: ${env.BUILD_URL}
"""
        }
        failure {
            mail to: "${env.NOTIFY_EMAIL}",
                 charset: 'UTF-8',
                 subject: "❌ FALLO: ${env.JOB_NAME} #${env.BUILD_NUMBER}",
                 body: """El pipeline falló.

Proyecto: ${env.JOB_NAME}
Build: #${env.BUILD_NUMBER}
Pruebas: ${env.RESUMEN_PRUEBAS ?: 'no se ejecutaron'}
Revisa la consola: ${env.BUILD_URL}console
"""
        }
    }
}

