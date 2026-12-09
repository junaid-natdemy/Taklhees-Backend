"""URL routing for Contact Enquiries & Service Proposals."""

from django.urls import path
from .views import (
    AdminContactDetailView,
    AdminContactListView,
    AdminNewsletterDetailView,
    AdminNewsletterListView,
    AdminProposalDetailView,
    AdminProposalListView,
    PublicContactSubmitView,
    PublicNewsletterSubscribeView,
    PublicProposalSubmitView,
)

urlpatterns = [
    path(
        'contact/submit/',
        PublicContactSubmitView.as_view(),
        name='enquiry-contact-submit',
    ),
    path(
        'proposals/submit/',
        PublicProposalSubmitView.as_view(),
        name='enquiry-proposal-submit',
    ),
    path(
        'admin/contacts',
        AdminContactListView.as_view(),
        name='enquiry-admin-contact-list',
    ),
    path(
        'admin/contacts/<int:pk>',
        AdminContactDetailView.as_view(),
        name='enquiry-admin-contact-detail',
    ),
    path(
        'admin/proposals',
        AdminProposalListView.as_view(),
        name='enquiry-admin-proposal-list',
    ),
    path(
        'admin/proposals/<int:pk>',
        AdminProposalDetailView.as_view(),
        name='enquiry-admin-proposal-detail',
    ),
    path(
        'newsletter/subscribe/',
        PublicNewsletterSubscribeView.as_view(),
        name='enquiry-newsletter-subscribe',
    ),
    path(
        'admin/newsletter',
        AdminNewsletterListView.as_view(),
        name='enquiry-admin-newsletter-list',
    ),
    path(
        'admin/newsletter/<int:pk>',
        AdminNewsletterDetailView.as_view(),
        name='enquiry-admin-newsletter-detail',
    ),
]
