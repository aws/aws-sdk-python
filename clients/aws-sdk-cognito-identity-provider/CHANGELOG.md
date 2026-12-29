# Changelog

## v0.16.0

### API Changes
* This release adds APIs that associate managed login branding and terms with multiple user pool clients and a MessageAction parameter on AdminResetUserPassword that lets administrators suppress the password-reset message so users receive a reset code only when they start password recovery themselves.

### Features
* Codegen sync for [smithy-python 5bbc59d..3a04a52](https://github.com/smithy-lang/smithy-python/compare/5bbc59d5f6f31e904bac744dc9af2bf324afec5d...3a04a522017af839f8cc913a12372521c1a3c467): Regenerate client code from smithy-python's Python runtime code generator

### Bug fixes
* Operations that the service model marks as not using SigV4 are no longer signed, so they work without AWS credentials. Previously the client signed them like every other operation and raised `IdentityChainError` when no credentials were configured. This affects `AssociateSoftwareToken`, `ChangePassword`, `CompleteWebAuthnRegistration`, `ConfirmDevice`, `ConfirmForgotPassword`, `ConfirmSignUp`, `DeleteUser`, `DeleteUserAttributes`, `DeleteWebAuthnCredential`, `ForgetDevice`, `ForgotPassword`, `GetDevice`, `GetTokensFromRefreshToken`, `GetUser`, `GetUserAttributeVerificationCode`, `GetUserAuthFactors`, `GlobalSignOut`, `InitiateAuth`, `ListDevices`, `ListUserSessions`, `ListWebAuthnCredentials`, `ResendConfirmationCode`, `RespondToAuthChallenge`, `RevokeToken`, `RevokeUserSession`, `SetUserMFAPreference`, `SetUserSettings`, `SignUp`, `StartWebAuthnRegistration`, `UpdateAuthEventFeedback`, `UpdateDeviceStatus`, `UpdateUserAttributes`, `VerifySoftwareToken`, and `VerifyUserAttribute`.

### Dependencies
* Bump `smithy-http` from `~=0.12.0` to `~=0.13.0`.
* Bump `smithy-aws-core` from `~=0.18.0` to `~=0.19.0`.
* Bump `smithy-core` from `~=0.15.0` to `~=0.16.0`.

## v0.15.0

### Features
* Initial client release with support for current Amazon Cognito Identity Provider operations.
