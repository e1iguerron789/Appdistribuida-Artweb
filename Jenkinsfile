// Pipeline de entrega continua de Artweb (Multibranch Pipeline).
//
// Estrategia de ramas: feature/* -> develop -> main
//   feature/*  Build, calidad de código y pruebas (feedback rápido)
//   develop    + cobertura de pruebas y análisis de seguridad
//   main       + entrega (paquete de release versionado)
//
// La lógica reutilizable está en ci/pipeline.groovy.
// No hay datos sensibles aquí: el token de GitHub es la credencial "github-token",
// el destinatario del correo es la variable NOTIFY_EMAIL de Jenkins, y las pruebas
// usan valores falsos (tests/conftest.py).

def ci
def SERVICIOS = ['auth_service', 'core_service', 'events_service', 'worker_service']
def SERVICIOS_CON_PRUEBAS = ['auth_service', 'core_service']

pipeline {
    agent any

    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        parallelsAlwaysFailFast()
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        // Cache compartida entre builds y ramas: los paquetes se descargan una sola vez
        PIP_CACHE_DIR = "${env.JENKINS_HOME}\\caches\\pip"
        NPM_CONFIG_CACHE = "${env.JENKINS_HOME}\\caches\\npm"
    }

    stages {
        stage('Checkout') {
            steps {
                script {
                    def scmVars = checkout scm
                    env.GIT_COMMIT = scmVars.GIT_COMMIT
                    env.GIT_URL = scmVars.GIT_URL
                    ci = load 'ci/pipeline.groovy'
                    ci.notificarGitHub('pending', "Build #${env.BUILD_NUMBER} en ejecución")
                }
            }
        }

        stage('Build') {
            steps {
                script {
                    ci.enParalelo(SERVICIOS) { svc ->
                        ci.prepararEntorno(svc)
                        ci.compilar(svc)
                    }
                }
            }
        }

        stage('Calidad de código') {
            steps {
                script {
                    def ramas = ci.ramasPorServicio(SERVICIOS, 'flake8 ') { svc -> ci.lintPython(svc) }
                    ramas['ESLint frontend'] = { ci.lintFrontend() }
                    parallel ramas
                }
            }
        }

        stage('Pruebas unitarias') {
            steps {
                script {
                    ci.limpiarReportes()
                    ci.enParalelo(SERVICIOS_CON_PRUEBAS) { svc ->
                        ci.pruebas(svc, ci.esRamaPrincipal())
                    }
                }
            }
            post {
                always {
                    script { ci.publicarResultados() }
                }
            }
        }

        stage('Seguridad (Bandit)') {
            when { anyOf { branch 'develop'; branch 'main' } }
            steps {
                script {
                    ci.enParalelo(SERVICIOS) { svc -> ci.seguridad(svc) }
                }
            }
        }

        stage('Entrega') {
            when { branch 'main' }
            steps {
                script { ci.empaquetarRelease() }
            }
        }
    }

    post {
        always {
            script {
                if (ci) { ci.enviarCorreo() }
            }
        }
        success {
            script {
                if (ci) { ci.notificarGitHub('success', "Pipeline OK: ${env.RESUMEN_PRUEBAS}") }
            }
        }
        failure {
            script {
                if (ci) { ci.notificarGitHub('failure', "Pipeline falló en el build #${env.BUILD_NUMBER}") }
            }
        }
    }
}
