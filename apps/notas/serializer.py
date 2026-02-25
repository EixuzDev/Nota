from rest_framework import serializers
from .models import User, Notas
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username','password','email','role']

    def create(self, validated_data):
            user = User(
                username = validated_data['username'],
                email = validated_data['email'],
                role = validated_data.get('role')
            )

            user.set_password(validated_data['password'])
            user.save()
            return user
        

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        token['username'] = user.username
        token['email'] = user.email
        token['role'] = user.role

        return token
    

class NotaSerializer(serializers.ModelSerializer):
    contenido = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Notas
        fields = '__all__'

