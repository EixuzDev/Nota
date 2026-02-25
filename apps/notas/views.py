from django.shortcuts import render
from django.db import transaction
from django.db.models import ProtectedError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.decorators import api_view, throttle_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from .models import User, Notas
from .serializer import RegisterSerializer, CustomTokenObtainPairSerializer, NotaSerializer
from .throttle import Usuario
from .permission import IsUser
# Create your views here.

class RegisterRole(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer


class CustomTokenObtainPairView(TokenObtainPairView):
    def post(self,request,*args,**kwargs):
        serializer = CustomTokenObtainPairSerializer(data = request.data)

        try:
            serializer.is_valid()
            response = super().post(request, *args, **kwargs)
            tokens = response.data

        except:
            return Response({'Error':'Credenciales Invalidas'}, status=status.HTTP_400_BAD_REQUEST)
        
        tokens = serializer.validated_data

        access_token = tokens['access']
        refresh_token = tokens['refresh']


        res = Response()

        res.data = {'Mensaje':'Login Exitoso!'}


        res.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=False,
            samesite='None',
            path='/',
            max_age=900 #15 minutos
        )

        res.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False,
            samesite='None',
            path='/',
            max_age=1800
        )

        return res
    

class CustomRefreshTokenView(TokenRefreshView):
    def post(self,request,*args,**kwargs):
        refresh_token = request.COOKIES.get('refresh_token')

        if not refresh_token:
            return Response({'Error':'Falta el token de autorización'}, status=status.HTTP_401_UNAUTHORIZED)
        

        try:
            request.data['refresh'] = refresh_token
            response = super().post(request,*args,**kwargs)
            tokens = response.data
            access_token = tokens['access']

            response = Response({
            'Mensaje': 'Token Refrescado'
            }, status=status.HTTP_200_OK)
        
            response.set_cookie(
            key='access_token',
            value=access_token,
            httponly=True,
            secure=True,
            samesite='None',
            path='/'
            )

            return response
        except:
            return Response({
                'Error': 'Token refresh invalido'
            }, status=status.HTTP_401_UNAUTHORIZED)
           

@api_view(['POST'])
def logout(request):
    try:
        response = Response({'mensaje': 'Logout exitoso!'})
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        return response
    except:
        return Response({'Error'}, status=status.HTTP_400_BAD_REQUEST)
    

@api_view(['GET','POST','PUT','DELETE'])
@throttle_classes([Usuario])
@permission_classes([IsAuthenticated, IsUser])
def notas_list(request, pk=None):

    if request.method == 'GET':
        nota = Notas.objects.all()
        serializer = NotaSerializer(nota, many=True)
        return Response(serializer.data)
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                serializer = NotaSerializer(data = request.data)
                if serializer.is_valid():
                    serializer.save()
                    return Response({'Mensaje':'Creado correctamente'}, status=status.HTTP_201_CREATED)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'Error':'Problema Interno en el servidor', 'detalle':str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    if request.method == 'PUT':
        try:
            nota = Notas.objects.get(pk=pk)
        except Notas.DoesNotExist:
            return Response({'Error:Lista no encontrada'}, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = NotaSerializer(nota,data = request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'Mensaje':'Editado Correctamente'}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    if request.method == 'DELETE':
        try:
            nota = Notas.objects.get(pk=pk)
        except Notas.DoesNotExist:
            return Response({'Error':'Lista no encotrada'}, status=status.HTTP_404_NOT_FOUND)
        try:
            with transaction.atomic():
                nota.delete()
                return Response({'Mensaje':'Eliminado correctamente'}, status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            return Response({'Error':'Problema Interno en el servidor'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)