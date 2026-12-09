"""Idempotent seed command for realistic UAE Contact Enquiries & Service Proposals."""

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from apps.enquiries.models import (
    ContactEnquiry,
    NewsletterSubscriber,
    ProposalAttachment,
    ServiceProposal,
)

CONTACT_SEEDS = [
    {
        'reference_code': 'TKH-CON-0001',
        'full_name': 'Ahmed Al Mansoori',
        'email': 'ahmed.mansoori@emiratesventures.ae',
        'phone': '+971504821930',
        'country': 'United Arab Emirates',
        'branch_name': 'Khalidiya',
        'branch_slug': 'khalidiya',
        'service': '',
        'message': 'We need assistance renewing our Abu Dhabi mainland commercial licence and updating the Tawtheeq tenancy contract before next week.',
        'status': 'new',
        'priority': 'high',
        'admin_notes': '',
    },
    {
        'reference_code': 'TKH-CON-0002',
        'full_name': 'Priya Nair',
        'email': 'priya.nair@meridianhealth.ae',
        'phone': '+971559102344',
        'country': 'India',
        'service': 'DOH Healthcare Licensing',
        'message': 'Inquiring about DOH facility licensing timelines and medical director credential verification for a new dental clinic in Al Khalidiya.',
        'status': 'in_review',
        'priority': 'urgent',
        'admin_notes': 'Assigned to Abu Dhabi healthcare licensing desk for preliminary checklist.',
    },
    {
        'reference_code': 'TKH-CON-0003',
        'full_name': 'Daniel Weber',
        'email': 'd.weber@alpineconsulting.de',
        'phone': '+971528841205',
        'country': 'Germany',
        'service': 'Corporate Bank Account & PRO',
        'message': 'Looking for ongoing monthly PRO retainer support for 6 employees in Dubai and Abu Dhabi, including visa renewals and Emirates ID.',
        'status': 'contacted',
        'priority': 'normal',
        'admin_notes': 'Shared corporate PRO retainer overview via email and WhatsApp.',
    },
    {
        'reference_code': 'TKH-CON-0004',
        'full_name': 'Fatima Al Suwaidi',
        'email': 'fatima@suwaidilogistics.ae',
        'phone': '+971563329018',
        'country': 'United Arab Emirates',
        'service': 'MOFA Document Attestation',
        'message': 'Need urgent MOFA and embassy attestation for commercial invoices and board resolution certificates.',
        'status': 'resolved',
        'priority': 'normal',
        'admin_notes': 'Attestation completed and couriered to Musaffah office.',
    },
    {
        'reference_code': 'TKH-CON-0005',
        'full_name': 'Omar Haddad',
        'email': 'omar.haddad@levantfoods.com',
        'phone': '+971587124409',
        'country': 'Jordan',
        'service': 'General Business Consultation',
        'message': 'Planning to expand our F&B distribution company into Abu Dhabi. Would like a 15-minute call to compare mainland vs KEZAD.',
        'status': 'new',
        'priority': 'normal',
        'admin_notes': '',
    },
]

PROPOSAL_SEEDS = [
    {
        'reference_code': 'TKH-PRP-0001',
        'full_name': 'Tariq Al Hashimi',
        'email': 'tariq@hashimiholdings.ae',
        'phone': '+971509912834',
        'nationality': 'United Arab Emirates',
        'emirate': 'Abu Dhabi',
        'service': 'ADMCC CCTV Permit & Security Approval',
        'category': 'compliance-permits',
        'message': 'Requesting a full proposal for ADMCC CCTV NOC, camera layout compliance, and annual AMC certification for our warehouse in Musaffah M-14.',
        'status': 'new',
        'priority': 'urgent',
        'admin_notes': '',
        'sample_pdf': 'musaffah-warehouse-floorplan.pdf',
    },
    {
        'reference_code': 'TKH-PRP-0002',
        'full_name': 'Elena Petrova',
        'email': 'elena@nordictech.io',
        'phone': '+971547782311',
        'nationality': 'United Kingdom',
        'emirate': 'Dubai',
        'service': 'DED Mainland LLC Company Formation',
        'category': 'business-setup',
        'message': 'Need an itemised setup proposal for a 100% foreign-owned technology consultancy LLC in Dubai, including initial approval, MOA notarisation, and 3 investor/staff visas.',
        'status': 'quoted',
        'priority': 'high',
        'admin_notes': 'Sent itemised AED quotation with DET fee breakdown.',
        'sample_pdf': 'passport-and-shareholder-summary.pdf',
    },
    {
        'reference_code': 'TKH-PRP-0003',
        'full_name': 'Dr. Khalid Al Qasimi',
        'email': 'khalid@alnoorpolyclinic.ae',
        'phone': '+971503118940',
        'nationality': 'United Arab Emirates',
        'emirate': 'Abu Dhabi',
        'service': 'DOH Healthcare Facility Licensing',
        'category': 'healthcare-licensing',
        'message': 'Expanding our outpatient clinic with 2 new specialty rooms. Please share proposal for DOH amendment, Civil Defence inspection, and Tawtheeq update.',
        'status': 'in_review',
        'priority': 'high',
        'admin_notes': 'Reviewing attached floor plan with Civil Defence specialist.',
        'sample_pdf': None,
    },
    {
        'reference_code': 'TKH-PRP-0004',
        'full_name': 'Rohan Deshmukh',
        'email': 'rohan@deshmukhcapital.in',
        'phone': '+971568829104',
        'nationality': 'India',
        'emirate': 'Abu Dhabi',
        'service': 'UAE 10-Year Golden Visa Nomination',
        'category': 'visa-services',
        'message': 'Applying under the AED 2M property investment / executive track along with spouse and two children. Requesting complete fee & document proposal.',
        'status': 'resolved',
        'priority': 'normal',
        'admin_notes': 'Proposal approved; Golden Visa file moved to processing.',
        'sample_pdf': None,
    },
    {
        'reference_code': 'TKH-PRP-0005',
        'full_name': 'Sophia Chen',
        'email': 'sophia.chen@pacificfreight.sg',
        'phone': '+971526604182',
        'nationality': 'Singapore',
        'emirate': 'Sharjah',
        'service': 'Free Zone Branch Registration',
        'category': 'business-setup',
        'message': 'Looking for cost and timeline proposal to register a logistics branch office in Sharjah Airport Free Zone (SAIF Zone).',
        'status': 'new',
        'priority': 'normal',
        'admin_notes': '',
        'sample_pdf': None,
    },
]


class Command(BaseCommand):
    help = 'Seed realistic UAE Contact Enquiries and Service Proposals idempotently.'

    def handle(self, *args, **options):
        created_contacts = 0
        for row in CONTACT_SEEDS:
            _, created = ContactEnquiry.objects.get_or_create(
                reference_code=row['reference_code'],
                defaults=row,
            )
            if created:
                created_contacts += 1

        created_proposals = 0
        for row in PROPOSAL_SEEDS:
            data = dict(row)
            sample_pdf = data.pop('sample_pdf', None)
            proposal, created = ServiceProposal.objects.get_or_create(
                reference_code=data['reference_code'],
                defaults=data,
            )
            if created:
                created_proposals += 1
                if sample_pdf and not proposal.attachments.exists():
                    pdf_bytes = (
                        b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n'
                    )
                    ProposalAttachment.objects.create(
                        proposal=proposal,
                        file=ContentFile(pdf_bytes, name=sample_pdf),
                        original_name=sample_pdf,
                        content_type='application/pdf',
                        file_size=len(pdf_bytes),
                    )

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {ContactEnquiry.objects.count()} contacts ({created_contacts} created) '
                f'and {ServiceProposal.objects.count()} proposals ({created_proposals} created).'
            )
        )

        subscriber_emails = [
            ('ceo@emiratesventures.ae', 'subscribed'),
            ('legal@almasaholdings.ae', 'subscribed'),
            ('operations@gulfmedgroup.ae', 'subscribed'),
            ('archive@formerpartner.ae', 'unsubscribed'),
        ]
        created_subs = 0
        for email, sub_status in subscriber_emails:
            _, created = NewsletterSubscriber.objects.get_or_create(
                email=email,
                defaults={'status': sub_status, 'source': 'business-briefing'},
            )
            if created:
                created_subs += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {NewsletterSubscriber.objects.count()} newsletter subscribers ({created_subs} created).'
            )
        )
