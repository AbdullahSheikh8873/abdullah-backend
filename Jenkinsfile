// D4.3 Backend pipeline. No credentials in this file: everything comes from the Jenkins Credentials store.
// Credentials needed (names only):
//   ec2-ssh-key   (SSH Username with private key, user: ubuntu)
//   backend-host  (Secret text: backend EC2 public IP/DNS, used for SSH)
//   db-host       (Secret text: RDS endpoint, from terraform output)
//   db-name       (Secret text)
//   db-user       (Secret text)
//   db-password   (Secret text)
pipeline {
    agent any
    options { timestamps() }

    environment {
        APP_DIR  = '/opt/task-backend'
        SSH_USER = 'ubuntu'
        SSH_OPTS = '-o StrictHostKeyChecking=accept-new'
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }

        stage('Validate') {
            // No unit tests in this app: byte-compile to catch syntax errors.
            steps { sh 'python3 -m py_compile app.py' }
        }

        stage('Deploy to backend EC2') {
            steps {
                withCredentials([string(credentialsId: 'backend-host', variable: 'BE_HOST'),
                                 string(credentialsId: 'db-host',      variable: 'DB_HOST'),
                                 string(credentialsId: 'db-name',      variable: 'DB_NAME'),
                                 string(credentialsId: 'db-user',      variable: 'DB_USER'),
                                 string(credentialsId: 'db-password',  variable: 'DB_PASSWORD')]) {
                    sshagent(credentials: ['ec2-ssh-key']) {
                        sh '''
                            ssh $SSH_OPTS $SSH_USER@$BE_HOST "sudo mkdir -p $APP_DIR && sudo chown $SSH_USER $APP_DIR"
                            rsync -az --delete --exclude .git -e "ssh $SSH_OPTS" ./ $SSH_USER@$BE_HOST:$APP_DIR/

                            # DB settings go to a root-only env file on the server (never on a command line).
                            printf 'DB_HOST=%s\\nDB_PORT=5432\\nDB_NAME=%s\\nDB_USER=%s\\nDB_PASSWORD=%s\\n' \
                              "$DB_HOST" "$DB_NAME" "$DB_USER" "$DB_PASSWORD" \
                              | ssh $SSH_OPTS $SSH_USER@$BE_HOST "sudo sh -c 'umask 077; cat > /etc/task-backend.env'"

                            ssh $SSH_OPTS $SSH_USER@$BE_HOST "cd $APP_DIR \
                              && sudo docker build -t task-backend . \
                              && (sudo docker rm -f task-backend || true) \
                              && sudo docker run -d --name task-backend --restart unless-stopped \
                                   -p 5000:5000 --env-file /etc/task-backend.env task-backend"
                        '''
                    }
                }
            }
        }

        // DB migrations: none needed. app.py creates the tasks table itself on the first request.

        stage('Smoke test') {
            steps {
                withCredentials([string(credentialsId: 'backend-host', variable: 'BE_HOST')]) {
                    sshagent(credentials: ['ec2-ssh-key']) {
                        // Port 5000 is open to the frontend only, so the check runs on the server itself.
                        // /api/health also queries the database, so this proves backend -> RDS works.
                        sh '''
                            ssh $SSH_OPTS $SSH_USER@$BE_HOST \
                              "curl --fail --silent --show-error --retry 10 --retry-delay 3 --retry-all-errors http://localhost:5000/api/health"
                        '''
                    }
                }
            }
        }
    }

    post {
        success { echo 'Backend deployed, /api/health is 200 (database connected).' }
        failure { echo 'Backend pipeline FAILED - check the stage logs above.' }
    }
}
