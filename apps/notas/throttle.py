from rest_framework.throttling import UserRateThrottle

class Usuario(UserRateThrottle):
    scope = 'usuario'