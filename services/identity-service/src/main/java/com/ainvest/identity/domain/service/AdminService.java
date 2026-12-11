package com.ainvest.identity.domain.service;

import com.ainvest.identity.api.dto.AdminStatsResponse;
import com.ainvest.identity.api.dto.AdminUserResponse;
import com.ainvest.identity.api.dto.AdminUsersResponse;
import com.ainvest.identity.domain.model.User;
import com.ainvest.identity.exception.NotAdminException;
import com.ainvest.identity.infrastructure.client.UserDataClient;
import com.ainvest.identity.infrastructure.client.UserDataClient.FinanceSummary;
import com.ainvest.identity.infrastructure.client.UserDataClient.IqSummary;
import com.ainvest.identity.infrastructure.repository.UserRepository;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

// no class-level transaction: users() calls Finance and IQ over HTTP, and a transaction would hold a database
// connection for the whole time; each repository call runs in its own short read.
@Service
public class AdminService {

    public static final String ADMIN = "ADMIN";
    static final int MAX_PAGE_SIZE = 100;

    private final UserRepository users;
    private final UserDataClient userData;

    public AdminService(UserRepository users, UserDataClient userData) {
        this.users = users;
        this.userData = userData;
    }

    // user01, user02 ... from the sign-up number, so the last label tells how many accounts were opened
    public static String label(Long userNo) {
        return userNo == null ? "user?" : String.format("user%02d", userNo);
    }

    // The gateway already lets only role=ADMIN tokens through; the role is checked again here against the database,
    // so an account that lost the role is refused at once, not when its 15-minute token runs out.
    public void requireAdmin(String callerId) {
        UUID id;
        try {
            id = UUID.fromString(callerId == null ? "" : callerId);
        } catch (IllegalArgumentException e) {
            throw new NotAdminException();
        }
        users.findById(id).filter(u -> ADMIN.equals(u.getRole())).orElseThrow(NotAdminException::new);
    }

    public AdminStatsResponse stats() {
        return new AdminStatsResponse(
                users.count(),
                users.countByEmailVerifiedTrue(),
                users.countByCreatedAtAfter(Instant.now().minus(Duration.ofDays(7))),
                users.countByRole(ADMIN));
    }

    // newest first; read-only: the admin page never changes another user's data
    public AdminUsersResponse users(int page, int size) {
        PageRequest request = PageRequest.of(Math.max(page, 0), Math.clamp(size, 1, MAX_PAGE_SIZE), Sort.by(Sort.Direction.DESC, "userNo"));
        List<User> pageUsers = users.findAll(request).getContent();

        Optional<Map<String, FinanceSummary>> profiles = userData.profiles();
        boolean iqAvailable = true;
        List<AdminUserResponse> rows = new ArrayList<>();
        for (User user : pageUsers) {
            String id = user.getId().toString();
            FinanceSummary finance = profiles.map(p -> p.get(id)).orElse(null);
            IqSummary iq = null;
            // no profile = no score, so IQ is asked only for users who have one
            if (finance != null && iqAvailable) {
                try {
                    iq = userData.latestIq(id).orElse(null);
                } catch (UserDataClient.IqUnavailable e) {
                    iqAvailable = false;
                }
            }
            rows.add(new AdminUserResponse(label(user.getUserNo()), user.getUserNo(), user.getRole(),
                    user.isEmailVerified(), user.getCreatedAt(), finance, iq));
        }
        return new AdminUsersResponse(request.getPageNumber(), request.getPageSize(), users.count(),
                profiles.isPresent(), profiles.isPresent() && iqAvailable, rows);
    }
}
