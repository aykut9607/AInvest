# syntax=docker/dockerfile:1
# Edge Gateway (YARP). Build context: services/edge-gateway
#   docker build -t ainvest/edge-gateway services/edge-gateway
# Needs Jwt__Secret (the same string as Identity's JWT_SECRET) and the cluster addresses
# (ReverseProxy__Clusters__<name>__Destinations__d1__Address); docker-compose.apps.yml sets them.

FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
# restore first, on its own layer: it only reruns when the project file changes
COPY src/EdgeGateway.Api/EdgeGateway.Api.csproj src/EdgeGateway.Api/
RUN dotnet restore src/EdgeGateway.Api/EdgeGateway.Api.csproj
COPY src/EdgeGateway.Api/ src/EdgeGateway.Api/
RUN dotnet publish src/EdgeGateway.Api/EdgeGateway.Api.csproj -c Release -o /out --no-restore

FROM mcr.microsoft.com/dotnet/aspnet:10.0 AS runtime
WORKDIR /app
COPY --from=build /out .
ENV ASPNETCORE_HTTP_PORTS=8080
EXPOSE 8080
# the image's non-root user
USER $APP_UID
ENTRYPOINT ["dotnet", "EdgeGateway.Api.dll"]
