package com.ainvest.identity.api.controller;

import com.ainvest.identity.api.dto.AdminStatsResponse;
import com.ainvest.identity.api.dto.AdminUsersResponse;
import com.ainvest.identity.domain.service.AdminService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

// Reached only through the gateway route identity-admin (policy "admin"). X-User-Id is written by the gateway
// from the token's sub; whatever a client sends in it is replaced.
@RestController
@RequestMapping("/api/admin")
public class AdminController {

    private final AdminService adminService;

    public AdminController(AdminService adminService) {
        this.adminService = adminService;
    }

    @GetMapping("/stats")
    public AdminStatsResponse stats(@RequestHeader(value = "X-User-Id", required = false) String callerId) {
        adminService.requireAdmin(callerId);
        return adminService.stats();
    }

    @GetMapping("/users")
    public AdminUsersResponse users(@RequestHeader(value = "X-User-Id", required = false) String callerId,
                                         @RequestParam(defaultValue = "0") int page,
                                         @RequestParam(defaultValue = "50") int size) {
        adminService.requireAdmin(callerId);
        return adminService.users(page, size);
    }
}
