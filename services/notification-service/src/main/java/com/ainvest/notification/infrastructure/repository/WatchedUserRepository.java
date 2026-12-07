package com.ainvest.notification.infrastructure.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

import com.ainvest.notification.domain.model.WatchedUser;

public interface WatchedUserRepository extends JpaRepository<WatchedUser, String> {

    @Modifying
    @Transactional
    @Query(value = "INSERT INTO watched_users (user_id) VALUES (:userId) ON CONFLICT (user_id) DO NOTHING", nativeQuery = true)
    int watch(@Param("userId") String userId);

    @Query("select w.userId from WatchedUser w order by w.userId")
    List<String> findAllUserIds();
}
