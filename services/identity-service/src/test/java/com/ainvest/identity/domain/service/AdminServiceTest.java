package com.ainvest.identity.domain.service;

import com.ainvest.identity.domain.model.User;
import com.ainvest.identity.exception.NotAdminException;
import com.ainvest.identity.api.dto.AdminUsersResponse;
import com.ainvest.identity.infrastructure.client.UserDataClient;
import com.ainvest.identity.infrastructure.client.UserDataClient.FinanceSummary;
import com.ainvest.identity.infrastructure.client.UserDataClient.IqSummary;
import com.ainvest.identity.infrastructure.repository.UserRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.data.domain.PageImpl;
import org.springframework.data.domain.Pageable;
import org.springframework.test.util.ReflectionTestUtils;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

class AdminServiceTest {

    private UserRepository users;
    private UserDataClient userData;
    private AdminService service;

    @BeforeEach
    void setUp() {
        users = mock(UserRepository.class);
        userData = mock(UserDataClient.class);
        service = new AdminService(users, userData);
    }

    private User user(String role) {
        User user = new User();
        user.setId(UUID.randomUUID());
        user.setRole(role);
        when(users.findById(user.getId())).thenReturn(Optional.of(user));
        return user;
    }

    @Test
    void anAdminInTheDatabase_IsLetThrough() {
        User admin = user("ADMIN");

        assertDoesNotThrow(() -> service.requireAdmin(admin.getId().toString()));
    }

    @Test
    void aUserWithoutTheRole_IsRefused_EvenIfTheGatewayLetItThrough() {
        User plain = user("USER");

        assertThrows(NotAdminException.class, () -> service.requireAdmin(plain.getId().toString()));
    }

    @Test
    void aMissingOrBrokenCallerId_IsRefused() {
        assertThrows(NotAdminException.class, () -> service.requireAdmin(null));
        assertThrows(NotAdminException.class, () -> service.requireAdmin("not-a-uuid"));
        assertThrows(NotAdminException.class, () -> service.requireAdmin(UUID.randomUUID().toString()));
    }

    @Test
    void userList_PageSizeIsCapped() {
        when(users.findAll(any(Pageable.class))).thenReturn(new PageImpl<>(List.of()));

        service.users(-3, 10_000);

        verify(users).findAll(argThat((Pageable p) -> p.getPageNumber() == 0 && p.getPageSize() == AdminService.MAX_PAGE_SIZE));
    }

    @Test
    void label_IsUserAndTheSignUpNumber() {
        assertEquals("user01", AdminService.label(1L));
        assertEquals("user60", AdminService.label(60L));
        assertEquals("user123", AdminService.label(123L));
    }

    @Test
    void userList_JoinsProfileAndScore_ByUserId_AndAsksIqOnlyForUsersWithAProfile() {
        User withProfile = user("USER");
        ReflectionTestUtils.setField(withProfile, "userNo", 2L);
        User withoutProfile = user("USER");
        ReflectionTestUtils.setField(withoutProfile, "userNo", 1L);
        when(users.findAll(any(Pageable.class))).thenReturn(new PageImpl<>(List.of(withProfile, withoutProfile)));
        when(users.count()).thenReturn(2L);
        FinanceSummary finance = new FinanceSummary(BigDecimal.valueOf(50_000), BigDecimal.valueOf(30_000), BigDecimal.ZERO,
                BigDecimal.ZERO, BigDecimal.valueOf(100_000), BigDecimal.ZERO, "MEDIUM");
        when(userData.profiles()).thenReturn(Optional.of(Map.of(withProfile.getId().toString(), finance)));
        when(userData.latestIq(withProfile.getId().toString())).thenReturn(Optional.of(new IqSummary(72, "HIGH", null, 65, "MEDIUM", null, 40, "LOW", null, 3)));

        AdminUsersResponse page = service.users(0, 50);

        assertTrue(page.financeAvailable());
        assertTrue(page.iqAvailable());
        assertEquals("user02", page.users().get(0).label());
        assertEquals(72, page.users().get(0).iq().score());
        assertEquals(finance, page.users().get(0).finance());
        assertNull(page.users().get(1).finance());
        verify(userData, never()).latestIq(withoutProfile.getId().toString());
    }

    @Test
    void userList_StillWorks_WhenFinanceIsDown() {
        User someone = user("USER");
        when(users.findAll(any(Pageable.class))).thenReturn(new PageImpl<>(List.of(someone)));
        when(userData.profiles()).thenReturn(Optional.empty());

        AdminUsersResponse page = service.users(0, 50);

        assertFalse(page.financeAvailable());
        assertFalse(page.iqAvailable());
        verify(userData, never()).latestIq(any());
    }
}
