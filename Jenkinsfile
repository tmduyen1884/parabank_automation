// Pipeline Jenkins (Declarative): chạy bộ test Python, TypeScript và Robot Framework cho ParaBank.
// Chạy tuần tự (không song song) vì ParaBank công khai giới hạn số request (HTTP 429).
// Hỗ trợ cả agent Windows (bat) và Linux (sh).

def run(String command) {
    if (isUnix()) { sh command } else { bat command }
}

pipeline {
    agent any

    options {
        timeout(time: 40, unit: 'MINUTES')
        timestamps()
        disableConcurrentBuilds()
    }

    parameters {
        booleanParam(name: 'USE_DOCKER_PARABANK', defaultValue: true,
                     description: 'Chạy ParaBank bằng Docker (cổng 8090) thay vì dùng ParaBank công khai hay bị lỗi/giới hạn request')
    }

    environment {
        PYTHONUTF8 = '1'
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Setup Python') {
            steps {
                script {
                    run('python -m venv .venv')
                    def py = isUnix() ? '.venv/bin/python' : '.venv\\Scripts\\python'
                    run("${py} -m pip install --upgrade pip")
                    run("${py} -m pip install -r requirements.txt")
                    run("${py} -m playwright install chromium")
                }
            }
        }

        stage('Start ParaBank (Docker)') {
            when { expression { params.USE_DOCKER_PARABANK == null || params.USE_DOCKER_PARABANK } }
            steps {
                script {
                    // Cổng 8090 vì Jenkins thường chiếm 8080
                    def py = isUnix() ? '.venv/bin/python' : '.venv\\Scripts\\python'
                    run('docker rm -f parabank-jenkins')
                    run('docker run -d --name parabank-jenkins -p 8090:8080 parasoft/parabank')
                    env.PARABANK_URL = 'http://localhost:8090/parabank/'
                    run("${py} scripts/wait_for_parabank.py ${env.PARABANK_URL} 300")
                }
            }
        }

        stage('Python tests: critical + high') {
            steps {
                script {
                    def py = isUnix() ? '.venv/bin/python' : '.venv\\Scripts\\python'
                    run("${py} -m pytest tests -v -m \"critical or high\" --junitxml=results-python-high.xml --alluredir=allure-results")
                }
            }
        }

        stage('Python tests: medium') {
            steps {
                script {
                    def py = isUnix() ? '.venv/bin/python' : '.venv\\Scripts\\python'
                    run("${py} -m pytest tests -v -m \"not critical and not high\" --junitxml=results-python-medium.xml --alluredir=allure-results")
                }
            }
        }

        stage('TypeScript tests') {
            steps {
                dir('typescript') {
                    script {
                        run('npm ci')
                        run('npx playwright install chromium')
                        run('npx playwright test')
                    }
                }
            }
        }

        stage('Robot Framework tests') {
            steps {
                script {
                    run('python -m venv .venv-robot')
                    def py = isUnix() ? '.venv-robot/bin/python' : '.venv-robot\\Scripts\\python'
                    def rfbrowser = isUnix() ? '.venv-robot/bin/rfbrowser' : '.venv-robot\\Scripts\\rfbrowser'
                    run("${py} -m pip install -r requirements-robot.txt")
                    run("${rfbrowser} init chromium")
                    def robot = isUnix() ? '.venv-robot/bin/robot' : '.venv-robot\\Scripts\\robot'
                    run("${robot} --outputdir robot/results robot/tests")
                }
            }
        }
    }

    post {
        always {
            script {
                if (params.USE_DOCKER_PARABANK == null || params.USE_DOCKER_PARABANK) {
                    try { run('docker rm -f parabank-jenkins') } catch (err) { echo "Không dọn được container: ${err}" }
                }
            }
            junit allowEmptyResults: true, testResults: 'results-python-*.xml'
            archiveArtifacts allowEmptyArchive: true, artifacts: 'allure-results/**, robot/results/**, typescript/playwright-report/**, test-results/**'
        }
    }
}
