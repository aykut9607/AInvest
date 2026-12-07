# syntax=docker/dockerfile:1
# Identity (Spring Boot, :8081, Postgres identity_db). Build context: services/identity-service
#   docker build -t ainvest/identity-service services/identity-service
# Settings by environment: SPRING_DATASOURCE_URL, DB_PASSWORD, JWT_SECRET (the same string as the gateway's Jwt__Secret).

# Maven from the image, not ./mvnw: the wrapper is stored without the executable bit and with Windows line endings
FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /src
COPY pom.xml .
RUN mvn -B -q dependency:go-offline
COPY src ./src
RUN mvn -B -q -DskipTests package && cp target/*.jar /app.jar

FROM eclipse-temurin:21-jre AS runtime
WORKDIR /app
# the security event log is written to logs/identity.log
RUN useradd --system --uid 10001 app && mkdir logs && chown app logs
COPY --from=build /app.jar app.jar
USER app
EXPOSE 8081
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "app.jar"]
