package com.ainvest.marketdata.config;

import io.swagger.v3.oas.models.Components;
import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Info;
import io.swagger.v3.oas.models.security.SecurityRequirement;
import io.swagger.v3.oas.models.security.SecurityScheme;
import io.swagger.v3.oas.models.servers.Server;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.List;

// the document behind contracts/openapi/market-data-service.yaml (OpenApiContractTest keeps the file equal to it).
// Clients reach the service only through the gateway (GET only, a valid token)
@Configuration
public class OpenApiConfig {

    @Bean
    public OpenAPI marketDataOpenApi() {
        return new OpenAPI()
                .info(new Info()
                        .title("AInvest Market Data Service")
                        .version("1.0.0")
                        .description("Market data: exchange rates from Frankfurter (ECB rates). /fx is live, behind "
                                + "Resilience4j (timeout, retry, circuit breaker; 503 + Retry-After when the source is down). "
                                + "/fx/latest and /fx/history read the stored snapshots of the tracked pairs (fetched every "
                                + "hour, stored when the published rate changed, kept 90 days; Couchbase in docker-compose). "
                                + "Any valid token is enough; the data is the same for every user."))
                .servers(List.of(new Server().url("http://localhost:5000").description("Edge gateway (the only way in)")))
                .components(new Components().addSecuritySchemes("bearer",
                        new SecurityScheme().type(SecurityScheme.Type.HTTP).scheme("bearer").bearerFormat("JWT")))
                .addSecurityItem(new SecurityRequirement().addList("bearer"));
    }
}
