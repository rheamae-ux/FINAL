from django.urls import path
from . import views

urlpatterns = [
    path('', views.home),

    # 👤 CUSTOMER AUTH
    path('login/', views.customer_login, name='customer_login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view),

    # 👤 CUSTOMER DASHBOARD
    path('dashboard/', views.user_dashboard, name='dashboard'),

    # 👑 ADMIN AUTH
    path('admin/login/', views.admin_login, name='admin_login'),
    path('admin-dashboard/', views.admin_dashboard),

    # REWARDS
    path('earn/', views.earn_points),
    path('redeem/<int:reward_id>/', views.redeem_reward),
    path('add-reward/', views.add_reward),
    path('edit-reward/<int:reward_id>/', views.edit_reward),
    path('delete-reward/<int:reward_id>/', views.delete_reward),
]