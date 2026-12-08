package com.ainvest.identity.config;

import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Info;
import io.swagger.v3.oas.models.servers.Server;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.List;

// the document behind contracts/openapi/identity-service.yaml (OpenApiContractTest keeps the file equal to it).
// The endpoints need no token: they are where the tokens come from
@Configuration
public class OpenApiConfig {

    @Bean
    public OpenAPI identityOpenApi() {
        return new OpenAPI()
                .info(new Info()
                        .title("AInvest Identity Service")
                        .version("1.0.0")
                        .description("Registration, login and refresh. Issues the JWT the gateway checks (HS512, "
                                + "iss ainvest-identity, aud ainvest-api, sub = user id; access 15 min, refresh 7 days, "
                                + "a refresh token works once). The gateway limits login to 5 attempts a minute per IP."))
                .servers(List.of(new Server().url("http://localhost:5000").description("Edge gateway (the only way in)")));
    }
}
