package com.ainvest.notification.config;

import io.swagger.v3.oas.models.Components;
import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Info;
import io.swagger.v3.oas.models.security.SecurityRequirement;
import io.swagger.v3.oas.models.security.SecurityScheme;
import io.swagger.v3.oas.models.servers.Server;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.List;

// the document behind contracts/openapi/notification-service.yaml (OpenApiContractTest keeps the file equal to it).
// Clients reach the service only through the gateway, which checks the token and that {userId} is the caller's own
@Configuration
public class OpenApiConfig {

    @Bean
    public OpenAPI notificationOpenApi() {
        return new OpenAPI()
                .info(new Info()
                        .title("AInvest Notification Service")
                        .version("1.0.0")
                        .description("Warnings before a money problem happens (upcoming payments, budget, a payment the "
                                + "cash forecast cannot cover), the cash forecast, spending records and the inbox. "
                                + "Every number and sentence is computed in code; `facts` carries the numbers."))
                .servers(List.of(new Server().url("http://localhost:5000").description("Edge gateway (the only way in)")))
                .components(new Components().addSecuritySchemes("bearer",
                        new SecurityScheme().type(SecurityScheme.Type.HTTP).scheme("bearer").bearerFormat("JWT")))
                .addSecurityItem(new SecurityRequirement().addList("bearer"));
    }
}
