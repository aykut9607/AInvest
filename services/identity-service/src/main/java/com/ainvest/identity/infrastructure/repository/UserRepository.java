package com.ainvest.identity.infrastructure.repository;

import com.ainvest.identity.domain.model.User;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;
import java.util.UUID;

public interface UserRepository extends JpaRepository<User, UUID> {

    Optional<User> findByEmailHash(String emailHash);

    long countByEmailVerifiedTrue();

    long countByCreatedAtAfter(java.time.Instant after);

    long countByRole(String role);

}