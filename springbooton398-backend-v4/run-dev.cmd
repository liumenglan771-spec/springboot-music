@echo off
setlocal
set "JAVA_HOME=D:\java_JDK"
set "MAVEN_HOME=D:\software\apache-maven-3.6.0"
set "PATH=%JAVA_HOME%\bin;%MAVEN_HOME%\bin;%PATH%"
cd /d "%~dp0"
echo [run-dev] JAVA_HOME=%JAVA_HOME%
echo [run-dev] MAVEN_HOME=%MAVEN_HOME%
call mvn.cmd -v
call mvn.cmd spring-boot:run
