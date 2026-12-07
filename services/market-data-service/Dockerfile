# syntax=docker/dockerfile:1
# Market Data (Spring Boot, :8082; exchange rates from Frankfurter, needs internet). Build context: services/market-data-service
#   docker build -t ainvest/market-data-service services/market-data-service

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
EXPOSE 8082
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "app.jar"]
