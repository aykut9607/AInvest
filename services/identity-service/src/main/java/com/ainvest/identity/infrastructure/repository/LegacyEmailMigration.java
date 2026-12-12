package com.ainvest.identity.infrastructure.repository;

import com.ainvest.identity.domain.service.EmailHasher;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;

// One-time step for databases made before 11 Dec 2026, when users.email held the plain address: every address is
// replaced by its hash (email_hash) and the email column is dropped, so no address stays in the database.
// Runs on every start but does nothing once the column is gone. Postgres (identity_db) only.
@Component
public class LegacyEmailMigration implements ApplicationRunner {

    private static final Logger log = LoggerFactory.getLogger(LegacyEmailMigration.class);

    private final JdbcTemplate jdbc;
    private final EmailHasher emailHasher;

    public LegacyEmailMigration(JdbcTemplate jdbc, EmailHasher emailHasher) {
        this.jdbc = jdbc;
        this.emailHasher = emailHasher;
    }

    @Override
    @Transactional
    public void run(ApplicationArguments args) {
        Integer columns = jdbc.queryForObject(
                "select count(*) from information_schema.columns where table_schema = current_schema() "
                        + "and table_name = 'users' and column_name = 'email'", Integer.class);
        if (columns == null || columns == 0) {
            return;
        }
        List<Map<String, Object>> rows = jdbc.queryForList("select id, email from users where email is not null and email_hash is null");
        for (Map<String, Object> row : rows) {
            jdbc.update("update users set email_hash = ? where id = ?", emailHasher.hash((String) row.get("email")), row.get("id"));
        }
        jdbc.execute("alter table users drop column email");
        log.info("Replaced {} e-mail addresses with their hash and dropped users.email", rows.size());
    }
}
