def isDemoAdminUser(request):
    # Local development should allow write operations for all authenticated admins.
    # The original project used this hook to block demo accounts from mutating data.
    return False
