from django.contrib import admin
from django.urls import include, path
from rest_framework import routers

from aaa_doser.views import PredictAAAView
from bsf_concept.views import BsfBoundsView, OptimizeBsfView, PredictBsfView
from db_connection.views import BsfDataViewSet, FlocculationDataViewSet, GroupViewSet, UserViewSet
from floc_analyzer.views import (
    FlocculantListView,
    FlocculationBoundsView,
    OptimizeFlocculationView,
    PredictECView,
    PredictPHView,
    PredictTurView,
    SurfaceWaterListView,
)
from sodis_forecast.views import SodisForecastView, SunHoursView

router = routers.DefaultRouter()
router.register("flocdata", FlocculationDataViewSet)
router.register("bsfdata", BsfDataViewSet)
router.register("users", UserViewSet)
router.register("groups", GroupViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("admin/", admin.site.urls),
    path("api-auth/", include("rest_framework.urls", namespace="rest_framework")),
    # Flocculation
    path("ec/", PredictECView.as_view()),
    path("ph/", PredictPHView.as_view()),
    path("tur/", PredictTurView.as_view()),
    path("sw/", SurfaceWaterListView.as_view()),
    path("floc/", FlocculantListView.as_view()),
    path("floc_bounds/", FlocculationBoundsView.as_view()),
    path("opt_tur/", OptimizeFlocculationView.as_view()),
    # Biosand filtration
    path("bsf/", PredictBsfView.as_view()),
    path("bsf_bounds/", BsfBoundsView.as_view()),
    path("opt_bsf/", OptimizeBsfView.as_view()),
    # Solar disinfection
    path("sodis/", SodisForecastView.as_view()),
    path("sun_hours/", SunHoursView.as_view()),
    # Activated alumina adsorption
    path("aaa/", PredictAAAView.as_view()),
]
