$ErrorActionPreference = "Stop"

$env:JAVA_HOME = "D:\java_JDK"
$env:MAVEN_HOME = "D:\software\apache-maven-3.6.0"
$env:Path = "$env:JAVA_HOME\bin;$env:MAVEN_HOME\bin;$env:Path"

Write-Host "[run-dev] JAVA_HOME=$env:JAVA_HOME"
Write-Host "[run-dev] MAVEN_HOME=$env:MAVEN_HOME"
mvn -v
mvn spring-boot:run
