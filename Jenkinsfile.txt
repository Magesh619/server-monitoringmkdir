
pipeline {
    agent any

    options {
        timestamps()
    }

    environment {
        DEPLOY_DIR = 'C:\\DevOps\\server-monitoring-deploy'
        APP_PORT = '5000'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Downloading source code from GitHub'
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                bat 'python -m pip install -r requirements.txt'
            }
        }

        stage('Run Tests') {
            steps {
                bat 'python -m unittest -v'
            }
        }

        stage('Prepare Deployment') {
            steps {
                powershell '''
                    New-Item -ItemType Directory `
                        -Force $env:DEPLOY_DIR | Out-Null

                    Copy-Item "$env:WORKSPACE\\app.py" `
                        "$env:DEPLOY_DIR\\app.py" -Force

                    Copy-Item "$env:WORKSPACE\\requirements.txt" `
                        "$env:DEPLOY_DIR\\requirements.txt" -Force
                '''
            }
        }

        stage('Deploy Application') {
            steps {
                powershell '''
                    $ErrorActionPreference = "Stop"

                    $deploy = $env:DEPLOY_DIR
                    $pidFile = "$deploy\\app.pid"

                    # Stop previous application
                    if (Test-Path $pidFile) {
                        $oldPid = Get-Content $pidFile

                        if ($oldPid -match '^\\d+$') {
                            $oldProcess = Get-Process `
                                -Id ([int]$oldPid) `
                                -ErrorAction SilentlyContinue

                            if ($oldProcess -and
                                $oldProcess.ProcessName -match "python") {
                                Stop-Process -Id ([int]$oldPid) -Force
                                Start-Sleep -Seconds 2
                            }
                        }

                        Remove-Item $pidFile -Force
                    }

                    # Find Python executable
                    $python = (Get-Command python.exe).Source

                    # Start application in background
                    $process = Start-Process `
                        -FilePath $python `
                        -ArgumentList "app.py" `
                        -WorkingDirectory $deploy `
                        -RedirectStandardOutput "$deploy\\app.log" `
                        -RedirectStandardError "$deploy\\error.log" `
                        -PassThru

                    Set-Content $pidFile $process.Id

                    Start-Sleep -Seconds 5

                    $process.Refresh()

                    if ($process.HasExited) {
                        Get-Content "$deploy\\error.log" `
                            -ErrorAction SilentlyContinue

                        throw "Application failed to start"
                    }

                    # Website health check
                    $response = Invoke-WebRequest `
                        -Uri "http://localhost:$env:APP_PORT/health" `
                        -UseBasicParsing `
                        -TimeoutSec 10

                    if ($response.StatusCode -ne 200) {
                        throw "Health check failed"
                    }

                    Write-Host "Application deployed successfully"
                    Write-Host "Website: http://localhost:5000"
                '''
            }
        }
    }

    post {
        success {
            echo 'CI/CD PIPELINE SUCCESSFUL!'
        }

        failure {
            echo 'PIPELINE FAILED - CHECK CONSOLE OUTPUT'
        }

        always {
            echo 'Pipeline execution completed'
        }
    }
}
