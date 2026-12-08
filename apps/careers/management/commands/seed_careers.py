"""Idempotent management command to seed realistic Takhlees Business career openings."""

from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.careers.models import JobOpening


SEED_JOBS = [
    {
        'slug': 'business-setup-consultant-dubai',
        'title': 'Business Setup Consultant',
        'department': 'Business Consulting',
        'location': 'Dubai, UAE',
        'employment_type': JobOpening.EmploymentTypeChoices.FULL_TIME,
        'icon': 'layers',
        'summary': (
            'Advise founders and corporate groups on UAE mainland, free zone, and '
            'ADDED/DED company formation, licensing structures, and regulatory approvals.'
        ),
        'description': (
            'As a Business Setup Consultant at Takhlees Business, you will guide local and '
            'international entrepreneurs through every stage of UAE company formation. You will '
            'evaluate business activities, recommend optimal mainland or free zone jurisdictions, '
            'and coordinate closely with our PRO and government relations specialists to deliver '
            'accurate, compliant licensing outcomes.'
        ),
        'responsibilities': [
            'Conduct structured discovery consultations to assess client business activities and ownership goals.',
            'Prepare jurisdiction comparisons across Dubai DED, Abu Dhabi ADDED, and major UAE free zones.',
            'Compile incorporation checklists, trade name reservations, and initial approval submissions.',
            'Coordinate with internal PRO and typing teams to track licensing, Emirates ID, and establishment card milestones.',
            'Maintain clear, proactive communication with founders and corporate stakeholders throughout onboarding.',
        ],
        'qualifications': [
            "Bachelor's degree in Business Administration, Commerce, Law, or a related discipline.",
            'Proven experience in UAE corporate services, business setup advisory, or commercial licensing.',
            'Strong familiarity with DED, ADDED, and UAE free zone regulatory frameworks.',
            'Fluency in English; Arabic proficiency is a strong advantage.',
        ],
        'skills': [
            'UAE Mainland & Free Zone Licensing',
            'Consultative Client Advisory',
            'Regulatory Documentation',
            'Stakeholder Communication',
            'CRM & Pipeline Management',
        ],
        'experience_requirements': 'Minimum 2–4 years of hands-on experience in UAE business setup or corporate PRO consultancy.',
        'benefits': [],
        'additional_info': 'Based in Dubai with periodic coordination across our Abu Dhabi and regional UAE offices.',
        'is_new': True,
        'is_featured': False,
        'display_order': 1,
        'days_ago': 0,
    },
    {
        'slug': 'client-relationship-executive-abu-dhabi',
        'title': 'Client Relationship Executive',
        'department': 'Client Services',
        'location': 'Abu Dhabi, UAE',
        'employment_type': JobOpening.EmploymentTypeChoices.FULL_TIME,
        'icon': 'users',
        'summary': (
            'Manage corporate client accounts, coordinate renewal timelines, and '
            'deliver responsive service across Takhlees Abu Dhabi branches.'
        ),
        'description': (
            'You will serve as the dedicated relationship partner for corporate retainer clients '
            'in Abu Dhabi, ensuring timely trade licence renewals, visa quotas, and government '
            'approvals while upholding Takhlees standards of clarity and responsiveness.'
        ),
        'responsibilities': [
            'Act as the primary point of contact for assigned corporate accounts across Abu Dhabi.',
            'Track upcoming trade licence, tenancy, and visa renewal dates to prevent compliance lapses.',
            'Coordinate document collection and status updates between clients and government typing desks.',
            'Resolve client enquiries promptly via phone, email, and in-branch consultations.',
        ],
        'qualifications': [
            "Bachelor's degree or equivalent diploma in Business, Communications, or Client Relations.",
            'Prior client-facing experience in UAE corporate services, typing centres, or B2B advisory.',
            'Excellent written and spoken English; Arabic is advantageous.',
        ],
        'skills': [
            'Account Management',
            'UAE Corporate Renewals',
            'Client Communication',
            'SLA Tracking',
        ],
        'experience_requirements': '1–3 years of experience in B2B client servicing or corporate administration in the UAE.',
        'benefits': [],
        'additional_info': '',
        'is_new': True,
        'is_featured': False,
        'display_order': 2,
        'days_ago': 1,
    },
    {
        'slug': 'pro-public-relations-officer-dubai',
        'title': 'PRO (Public Relations Officer)',
        'department': 'Government Relations',
        'location': 'Dubai, UAE',
        'employment_type': JobOpening.EmploymentTypeChoices.FULL_TIME,
        'icon': 'file-text',
        'summary': (
            'Handle MOHRE, ICP, GDRFA, and DED submissions, visa processing, '
            'Emirates ID coordination, and government clearance workflows.'
        ),
        'description': (
            'Our PRO team represents corporate clients across UAE ministries and municipal '
            'authorities. You will manage employment visas, Golden Visa files, labour quotas, '
            'and commercial licence amendments with precision and regulatory accuracy.'
        ),
        'responsibilities': [
            'Process employment, investor, family, and Golden Visa applications via ICP, GDRFA, and MOHRE.',
            'Manage establishment card renewals, labour card issuances, and Emirates ID typing workflows.',
            'Represent corporate clients at DED, Amer, Tasheel, and municipal service centres.',
            'Stay updated on UAE immigration, labour, and commercial licensing circulars.',
        ],
        'qualifications': [
            'Valid UAE driving licence and deep operational knowledge of Dubai & Federal government portals.',
            'Proven track record handling MOHRE, GDRFA, ICP, and DED/ADDED procedures.',
            'Bilingual Arabic and English communication strongly preferred.',
        ],
        'skills': [
            'MOHRE & Tasheel',
            'GDRFA & ICP Portals',
            'DED / ADDED Submissions',
            'Visa & Labour Compliance',
        ],
        'experience_requirements': '3+ years of dedicated UAE PRO experience handling corporate portfolios.',
        'benefits': [],
        'additional_info': '',
        'is_new': False,
        'is_featured': True,
        'display_order': 3,
        'days_ago': 2,
    },
    {
        'slug': 'marketing-executive-dubai',
        'title': 'Marketing Executive',
        'department': 'Marketing & Communications',
        'location': 'Dubai, UAE',
        'employment_type': JobOpening.EmploymentTypeChoices.FULL_TIME,
        'icon': 'megaphone',
        'summary': (
            'Drive brand campaigns, digital content, and B2B lead generation '
            'across Takhlees Business corporate and advisory services.'
        ),
        'description': (
            'Work alongside leadership and advisory teams to communicate Takhlees Business '
            'services across digital channels, editorial guides, and branch campaigns tailored '
            'to entrepreneurs and corporate decision-makers in the UAE.'
        ),
        'responsibilities': [
            'Plan and execute digital marketing campaigns for business setup, PRO, and sectoral approval services.',
            'Coordinate editorial content, service landing copy, and regulatory update briefings.',
            'Track campaign performance and lead quality in collaboration with branch advisory teams.',
        ],
        'qualifications': [
            "Bachelor's degree in Marketing, Communications, or a related field.",
            'Experience in B2B or professional services marketing within the UAE.',
            'Strong copywriting, campaign analytics, and content coordination skills.',
        ],
        'skills': [
            'B2B Lead Generation',
            'Content & Editorial Strategy',
            'SEO & Campaign Analytics',
            'Brand Communications',
        ],
        'experience_requirements': '2+ years in B2B digital marketing or corporate communications.',
        'benefits': [],
        'additional_info': '',
        'is_new': True,
        'is_featured': False,
        'display_order': 4,
        'days_ago': 3,
    },
    {
        'slug': 'senior-typing-document-clearing-specialist-abu-dhabi',
        'title': 'Senior Typing & Document Clearing Specialist',
        'department': 'Document Clearing',
        'location': 'Abu Dhabi, UAE',
        'employment_type': JobOpening.EmploymentTypeChoices.FULL_TIME,
        'icon': 'shield',
        'summary': (
            'Prepare accurate bilingual Arabic/English typing applications for '
            'TASHEEL, TAMM, ICP, and Abu Dhabi Chamber procedures.'
        ),
        'description': (
            'Deliver high-accuracy government typing and document clearance services at our '
            'Abu Dhabi operations desk, supporting both corporate retainers and walk-in clients.'
        ),
        'responsibilities': [
            'Prepare and submit bilingual applications on TAMM, TASHEEL, ICP, and Abu Dhabi Chamber portals.',
            'Verify supporting legal, identity, and commercial documents prior to submission.',
            'Maintain zero-error compliance and clear turnaround tracking for branch clients.',
        ],
        'qualifications': [
            'High proficiency in Arabic and English typing and official UAE government forms.',
            'Hands-on experience in a UAE typing centre or corporate document clearing desk.',
        ],
        'skills': [
            'TAMM & ADDED Portals',
            'TASHEEL & ICP Typing',
            'Bilingual Arabic/English',
            'Document Verification',
        ],
        'experience_requirements': '2–5 years of UAE typing centre or document clearing experience.',
        'benefits': [],
        'additional_info': '',
        'is_new': False,
        'is_featured': True,
        'display_order': 5,
        'days_ago': 5,
    },
    {
        'slug': 'corporate-compliance-tax-coordinator-dubai',
        'title': 'Corporate Compliance & Tax Coordinator',
        'department': 'Compliance & Advisory',
        'location': 'Dubai, UAE',
        'employment_type': JobOpening.EmploymentTypeChoices.FULL_TIME,
        'icon': 'landmark',
        'summary': (
            'Support UAE Corporate Tax registration, VAT filings, ESR reviews, and '
            'statutory compliance documentation for SMEs.'
        ),
        'description': (
            'Assist SME and corporate clients with Federal Tax Authority registrations, '
            'quarterly VAT compliance calendars, and statutory record-keeping.'
        ),
        'responsibilities': [
            'Prepare FTA portal registrations for UAE Corporate Tax and VAT.',
            'Coordinate client financial documentation and filing deadlines.',
            'Maintain organized statutory compliance logs across active client entities.',
        ],
        'qualifications': [
            "Bachelor's degree in Accounting, Finance, or Business Administration.",
            'Working knowledge of UAE VAT and Corporate Tax regulations.',
        ],
        'skills': [
            'FTA Portal Compliance',
            'UAE Corporate Tax & VAT',
            'Client Documentation',
        ],
        'experience_requirements': '1–3 years in UAE tax administration or corporate compliance.',
        'benefits': [],
        'additional_info': '',
        'is_new': False,
        'is_featured': False,
        'display_order': 6,
        'days_ago': 7,
    },
    {
        'slug': 'branch-operations-coordinator-al-ain',
        'title': 'Branch Operations Coordinator',
        'department': 'Branch Operations',
        'location': 'Al Ain, UAE',
        'employment_type': JobOpening.EmploymentTypeChoices.FULL_TIME,
        'icon': 'building',
        'summary': (
            'Oversee daily front-desk service quality, client queue flow, and '
            'application tracking at our Al Ain branch.'
        ),
        'description': (
            'Ensure smooth daily branch operations in Al Ain by coordinating service desks, '
            'client intake, and timely delivery of government typing and PRO applications.'
        ),
        'responsibilities': [
            'Coordinate daily front-desk workflow and client service standards at the Al Ain branch.',
            'Monitor application turnaround times and escalate pending approvals.',
            'Support branch reporting and inter-branch coordination.',
        ],
        'qualifications': [
            'Experience in branch administration, customer operations, or UAE service centres.',
            'Strong organizational and bilingual communication skills.',
        ],
        'skills': [
            'Branch Operations',
            'Client Hospitality',
            'Workflow Coordination',
        ],
        'experience_requirements': '2+ years in operations or branch coordination.',
        'benefits': [],
        'additional_info': '',
        'is_new': False,
        'is_featured': False,
        'display_order': 7,
        'days_ago': 10,
    },
    {
        'slug': 'arabic-english-legal-translator-contract',
        'title': 'Arabic–English Legal Translator',
        'department': 'Legal & Attestation',
        'location': 'Abu Dhabi, UAE',
        'employment_type': JobOpening.EmploymentTypeChoices.CONTRACT,
        'icon': 'globe',
        'summary': (
            'Deliver certified Arabic-English legal translations for MOAs, POAs, '
            'court documents, and MOFA attestation packages.'
        ),
        'description': (
            'Provide accurate, Ministry of Justice-compliant Arabic and English legal '
            'translations for corporate contracts, powers of attorney, and official attestations.'
        ),
        'responsibilities': [
            'Translate Memoranda of Association, Powers of Attorney, board resolutions, and official certificates.',
            'Review translated legal drafts for terminology accuracy and formatting compliance.',
            'Coordinate with attestation teams for MOFA and notary submissions.',
        ],
        'qualifications': [
            "Bachelor's degree in Translation, Law, or Linguistics.",
            'Proven experience in UAE legal translation and corporate documentation.',
        ],
        'skills': [
            'Arabic–English Legal Translation',
            'MOA & POA Drafting',
            'Attestation Standards',
        ],
        'experience_requirements': '3+ years in legal translation within the UAE.',
        'benefits': [],
        'additional_info': 'Contract engagement with flexible project volume.',
        'is_new': False,
        'is_featured': False,
        'display_order': 8,
        'days_ago': 14,
    },
]


class Command(BaseCommand):
    help = 'Seed realistic Takhlees Business UAE career openings idempotently.'

    def handle(self, *args, **options):
        now = timezone.now()
        created_count = 0
        updated_count = 0

        for item in SEED_JOBS:
            days_ago = item['days_ago']
            defaults = {
                'title': item['title'],
                'department': item['department'],
                'location': item['location'],
                'employment_type': item['employment_type'],
                'icon': item['icon'],
                'summary': item['summary'],
                'description': item['description'],
                'responsibilities': item['responsibilities'],
                'qualifications': item['qualifications'],
                'skills': item['skills'],
                'experience_requirements': item['experience_requirements'],
                'benefits': item['benefits'],
                'additional_info': item['additional_info'],
                'is_new': item['is_new'],
                'is_featured': item['is_featured'],
                'is_active': True,
                'is_published': True,
                'display_order': item['display_order'],
                'published_at': now - timedelta(days=days_ago),
            }
            _, created = JobOpening.objects.update_or_create(
                slug=item['slug'],
                defaults=defaults,
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded careers: {created_count} created, {updated_count} updated '
                f'(total active/published: {JobOpening.objects.filter(is_active=True, is_published=True).count()}).'
            )
        )
