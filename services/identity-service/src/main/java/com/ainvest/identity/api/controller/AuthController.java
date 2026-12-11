package com.ainvest.identity.api.controller;

import com.ainvest.identity.api.dto.AuthResponse;
import com.ainvest.identity.api.dto.EmailRequest;
import com.ainvest.identity.api.dto.MessageResponse;
import com.ainvest.identity.api.dto.ResetPasswordRequest;
import com.ainvest.identity.api.dto.VerifyEmailRequest;
import com.ainvest.identity.domain.service.EmailCodeService;
import com.ainvest.identity.api.dto.LoginRequest;
import com.ainvest.identity.api.dto.RefreshRequest;
import com.ainvest.identity.api.dto.RegisterRequest;
import com.ainvest.identity.domain.service.AuthService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/auth")
public class AuthController {

    // one answer whether or not the address has an account: the API never tells which addresses are registered
    static final String CODE_SENT = "If this e-mail address has an account, a code has been sent to it";

    private final AuthService authService;
    private final EmailCodeService emailCodes;

    public AuthController(AuthService authService, EmailCodeService emailCodes) {
        this.authService = authService;
        this.emailCodes = emailCodes;
    }

    // @Valid runs the constraints on the request records; failures are turned into 400 by GlobalExceptionHandler
    @PostMapping("/register")
    public ResponseEntity<AuthResponse> register(@Valid @RequestBody RegisterRequest request) {
        return ResponseEntity.ok(authService.register(request));
    }

    @PostMapping("/login")
    public ResponseEntity<AuthResponse> login(@Valid @RequestBody LoginRequest request) {
        return ResponseEntity.ok(authService.login(request));
    }

    @PostMapping("/refresh")
    public ResponseEntity<AuthResponse> refresh(@Valid @RequestBody RefreshRequest request) {
        return ResponseEntity.ok(authService.refresh(request));
    }

    // forgot password, step 1: a 6-digit code goes to the address (15 minutes, 5 tries)
    @PostMapping("/forgot-password")
    public ResponseEntity<MessageResponse> forgotPassword(@Valid @RequestBody EmailRequest request) {
        emailCodes.requestPasswordReset(request.email());
        return ResponseEntity.accepted().body(new MessageResponse(CODE_SENT));
    }

    // forgot password, step 2: the code and the new password; every signed-in device is signed out
    @PostMapping("/reset-password")
    public ResponseEntity<MessageResponse> resetPassword(@Valid @RequestBody ResetPasswordRequest request) {
        emailCodes.resetPassword(request.email(), request.code(), request.newPassword());
        return ResponseEntity.ok(new MessageResponse("Password changed; sign in with the new password"));
    }

    // the code from the mail sent at registration
    @PostMapping("/verify-email")
    public ResponseEntity<MessageResponse> verifyEmail(@Valid @RequestBody VerifyEmailRequest request) {
        emailCodes.verifyEmail(request.email(), request.code());
        return ResponseEntity.ok(new MessageResponse("E-mail address verified"));
    }

    @PostMapping("/verify-email/resend")
    public ResponseEntity<MessageResponse> resendVerification(@Valid @RequestBody EmailRequest request) {
        emailCodes.resendVerification(request.email());
        return ResponseEntity.accepted().body(new MessageResponse(CODE_SENT));
    }
}