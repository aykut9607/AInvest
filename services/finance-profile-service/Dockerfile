# syntax=docker/dockerfile:1
# Finance Profile (Postgres finance_db). Build context: services/finance-profile-service
#   service:    docker build --target runtime    -t ainvest/finance-profile         services/finance-profile-service
#   migrations: docker build --target migrations -t ainvest/finance-profile-migrations services/finance-profile-service
# The service needs ConnectionStrings__FinanceDb and FinancialIqService__BaseUrl. The migrations image is an EF Core
# bundle: run it once before the service with --connection "<same connection string>" (docker-compose.apps.yml does).

FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY src/FinanceProfile.Api/FinanceProfile.Api.csproj src/FinanceProfile.Api/
RUN dotnet restore src/FinanceProfile.Api/FinanceProfile.Api.csproj
COPY src/FinanceProfile.Api/ src/FinanceProfile.Api/
RUN dotnet publish src/FinanceProfile.Api/FinanceProfile.Api.csproj -c Release -o /out --no-restore

# the migrations as one executable (dotnet ef migrations bundle), the same ones "dotnet ef database update" applies
FROM build AS bundle
RUN dotnet tool install --global dotnet-ef --version 10.0.9
ENV PATH="${PATH}:/root/.dotnet/tools"
RUN dotnet ef migrations bundle --project src/FinanceProfile.Api/FinanceProfile.Api.csproj --configuration Release -o /bundle/efbundle

FROM mcr.microsoft.com/dotnet/aspnet:10.0 AS migrations
WORKDIR /bundle
COPY --from=bundle /bundle/efbundle .
USER $APP_UID
ENTRYPOINT ["./efbundle"]

FROM mcr.microsoft.com/dotnet/aspnet:10.0 AS runtime
WORKDIR /app
COPY --from=build /out .
ENV ASPNETCORE_HTTP_PORTS=8080
EXPOSE 8080
USER $APP_UID
ENTRYPOINT ["dotnet", "FinanceProfile.Api.dll"]
