# syntax=docker/dockerfile:1
# Financial IQ (SQL Server financial_iq_db). Build context: services/financial-iq-service
#   service:    docker build --target runtime    -t ainvest/financial-iq            services/financial-iq-service
#   migrations: docker build --target migrations -t ainvest/financial-iq-migrations services/financial-iq-service
# The service needs ConnectionStrings__FinancialIqDb. The migrations image (EF Core bundle: tables, procedures,
# functions, scoring rule versions) runs once before it with --connection "<same connection string>".

FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY src/FinancialIQ.Api/FinancialIQ.Api.csproj src/FinancialIQ.Api/
RUN dotnet restore src/FinancialIQ.Api/FinancialIQ.Api.csproj
COPY src/FinancialIQ.Api/ src/FinancialIQ.Api/
RUN dotnet publish src/FinancialIQ.Api/FinancialIQ.Api.csproj -c Release -o /out --no-restore

FROM build AS bundle
RUN dotnet tool install --global dotnet-ef --version 10.0.9
ENV PATH="${PATH}:/root/.dotnet/tools"
RUN dotnet ef migrations bundle --project src/FinancialIQ.Api/FinancialIQ.Api.csproj --configuration Release -o /bundle/efbundle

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
ENTRYPOINT ["dotnet", "FinancialIQ.Api.dll"]
