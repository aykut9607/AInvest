package com.ainvest.notification.api;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/**
 * contracts/openapi/notification-service.yaml is the service's API as the code describes it (springdoc). An endpoint
 * or a field that changes without the contract file failing here would change the contract silently. Needs the
 * postgres container, like NotificationFlowTest.
 * <p>
 * After an intended change: {@code .\mvnw.cmd test -Dtest=OpenApiContractTest -Dopenapi.write=true}, then review the
 * diff of the yaml file like any other change.
 */
@SpringBootTest(properties = {"notification.scheduler.enabled=false", "notification.reminders.enabled=false"})
@AutoConfigureMockMvc
class OpenApiContractTest {

    private static final Path CONTRACT = Path.of("..", "..", "contracts", "openapi", "notification-service.yaml");
    private static final String HEADER = """
            # Generated from the code (springdoc) by OpenApiContractTest; do not edit by hand.
            # Regenerate: cd services/notification-service; .\\mvnw.cmd test -Dtest=OpenApiContractTest -Dopenapi.write=true
            """;

    @Autowired
    private MockMvc mvc;

    @Test
    void theContractFile_isTheApiOfTheCode() throws Exception {
        String generated = HEADER + mvc.perform(get("/v3/api-docs.yaml"))
                .andExpect(status().isOk())
                .andReturn().getResponse().getContentAsString(StandardCharsets.UTF_8).replace("\r\n", "\n");

        if (Boolean.getBoolean("openapi.write")) {
            Files.writeString(CONTRACT, generated, StandardCharsets.UTF_8);
            return;
        }
        String saved = Files.readString(CONTRACT, StandardCharsets.UTF_8).replace("\r\n", "\n");
        assertThat(saved)
                .as("contracts/openapi/notification-service.yaml is not the API of the code. If the change is intended: "
                        + ".\\mvnw.cmd test -Dtest=OpenApiContractTest -Dopenapi.write=true")
                .isEqualTo(generated);
    }
}
