pipeline {

    agent any

    environment {
        APP_DIR = "${WORKSPACE}"
        APP_PORT = "5001"
        DATA_DIR = "${WORKSPACE}/jenkins-data"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Setup') {
            steps {
                sh '''
                    python3 -m venv venv

                    ./venv/bin/pip install \
                    -r requirements.txt

                    ./venv/bin/pip install pytest
                '''
            }
        }

        stage('Test') {
            steps {
                sh '''
                    ./venv/bin/pytest -v test_app.py
                '''
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    mkdir -p "$DATA_DIR"

                    fuser -k ${APP_PORT}/tcp || true

                    JENKINS_NODE_COOKIE=dontKillMe \
                    DATA_DIR="$DATA_DIR" \
                    nohup ./venv/bin/flask \
                    --app app run \
                    --host 0.0.0.0 \
                    --port ${APP_PORT} \
                    > app.log 2>&1 < /dev/null &
                '''
            }
        }

        stage('Verify') {
            steps {
                sh '''
                    for i in $(seq 1 15); do
                        if curl -fsS \
                        http://127.0.0.1:${APP_PORT}; then
                            break
                        fi
                        sleep 2
                    done

                    curl -f \
                    http://127.0.0.1:${APP_PORT}

                    echo "${BUILD_NUMBER}" > version.txt
                '''

                archiveArtifacts artifacts:
                    'app.py,requirements.txt,version.txt,app.log',
                    fingerprint: true
            }
        }
    }
}
