from django.contrib.auth.models import Group, User
from rest_framework import permissions, viewsets

from db_connection.models import bsf_data, flocculation_data
from db_connection.serializers import (
    BsfDataSerializer,
    FlocculationDataSerializer,
    GroupSerializer,
    UserSerializer,
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.order_by("-date_joined")
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]


class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.order_by("id")
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAdminUser]


# Everyone can read the research data; writing needs an account with the matching rights
# (see DEFAULT_PERMISSION_CLASSES in the settings).
class FlocculationDataViewSet(viewsets.ModelViewSet):
    queryset = flocculation_data.objects.order_by("id")
    serializer_class = FlocculationDataSerializer


class BsfDataViewSet(viewsets.ModelViewSet):
    queryset = bsf_data.objects.order_by("id")
    serializer_class = BsfDataSerializer
