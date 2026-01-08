from django.contrib import admin
from django.urls import path
from kindkartapp import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('',views.index,name='index'),
    path('About',views.About,name='About'),
    path('contact',views.contact,name='contact'),

    path('logins',views.logins,name='logins'),
    path('logouts',views.logouts,name='logouts'),
    #admin
    path('admindashboard',views.admindashboard,name='admindashboard'),
    path('view_all_items',views.view_all_items,name='view_all_items'),
    path('view_users',views.view_users,name='view_users'),
    path('manage_claims',views.manage_claims,name='manage_claims'),
    path('approve-claim/<int:claim_id>/', views.approve_claim, name='approve_claim'),
    path('reject-claim/<int:claim_id>/', views.reject_claim, name='reject_claim'),
    path('delete_user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('approve/<int:id>/', views.approve, name='approve'),
    path('add_category',views.add_category,name='add_category'),
    path('resolve-dispute/<int:claim_id>/', views.resolve_dispute, name='resolve_dispute'),
    path('donation-history/', views.donation_history_admin, name='donation_history_admin'),




      
    #charity
    path('charityhome',views.charityhome,name='charityhome'),
    path('charity_reg',views.charity_reg,name='charity_reg'),
    path('available_items', views.available_items, name='available_items'),
    path('claim/<int:item_id>/', views.claim_item, name='claim_item'),
    path('my-claims/', views.my_claims, name='my_claims'),
    # path('manage-claims/', views.manage_claims, name='manage_claims'),
    path('tracked_claims/', views.tracked_claims, name='tracked_claims'),
    path('raise-dispute/<int:claim_id>/', views.raise_dispute, name='raise_dispute'),


    #donor
    path('donorhome',views.donorhome,name='donorhome'),
    path('donor_reg',views.donor_reg,name='donor_reg'),
    path('add_items',views.add_items,name='add_items'),
    path('my_items/', views.my_items, name='my_items'),
    path('edit_item/<int:item_id>/', views.edit_item, name='edit_item'),
    path('delete_item/<int:item_id>/', views.delete_item, name='delete_item'),
    path('notifications/', views.my_notifications, name='my_notifications'),
    path('donor/notifications/', views.donor_notifications, name='donor_notifications'),
   
    

  
    path('donor_disputes', views.donor_disputes, name='donor_disputes'),
    path('contact', views.contact, name='contact'),
 




    path('password_reset/', auth_views.PasswordResetView.as_view(), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),
]