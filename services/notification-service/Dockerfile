# syntax=docker/dockerfile:1
# Notification (Spring Boot, :8083, Postgres notification_db, Flyway builds the schema on start).
# Build context: services/notification-service
#   docker build -t ainvest/notification-service services/notification-service
# Settings by environment: SPRING_DATASOURCE_URL, DB_PASSWORD, FINANCE_BASE_URL.

FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /src
COPY pom.xml .
RUN mvn -B -q dependency:go-offline
COPY src ./src
RUN mvn -B -q -DskipTests package && cp target/*.jar /app.jar

FROM eclipse-temurin:21-jre AS runtime
WORKDIR /app
RUN useradd --system --uid 10001 app
COPY --from=build /app.jar app.jar
USER app
EXPOSE 8083
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "app.jar"]
