"""Management command to seed default UAE FAQ categories and 30 FAQ items (6 per category)."""

from django.core.management.base import BaseCommand
from apps.faqs.models import FaqCategory, FaqItem

SEED_CATEGORIES = [
    {'slug': 'general', 'label': 'General', 'icon_key': 'general', 'display_order': 1},
    {'slug': 'company-setup', 'label': 'Company Setup', 'icon_key': 'company-setup', 'display_order': 2},
    {'slug': 'pro-services', 'label': 'PRO Services', 'icon_key': 'pro-services', 'display_order': 3},
    {'slug': 'visas', 'label': 'Visas', 'icon_key': 'visas', 'display_order': 4},
    {'slug': 'documentation', 'label': 'Documentation', 'icon_key': 'documentation', 'display_order': 5},
]

SEED_ITEMS = [
    # GENERAL (6)
    (
        'general',
        'How can I start a business in the UAE as a foreign investor?',
        'Choose your jurisdiction (Mainland or Free Zone), select approved business activities, reserve a trade name, and secure authority approvals. Requirements vary by emirate and activity, and Takhlees handles every step through licence issuance.',
    ),
    (
        'general',
        'What are the main steps involved in establishing a UAE business?',
        'The core flow covers legal structure selection, trade name reservation, initial approval, registered lease setup (Ejari or Tawtheeq), constitutional signing, and licence fee payment. Regulated sectors may require extra authority sign-offs.',
    ),
    (
        'general',
        'Can Takhlees assist with the complete business setup process?',
        'Yes. Takhlees Transactions and Typing SPC - LLC manages Mainland and Free Zone company formation, trade licence renewals, corporate PRO services, Arabic typing, attestation, and visas across Abu Dhabi, Dubai, and the UAE.',
    ),
    (
        'general',
        'Which emirates does Takhlees serve across the UAE?',
        'Takhlees supports clients across Abu Dhabi, Dubai, and wider UAE emirates through our corporate PRO and documentation desks, handling Mainland and Free Zone licensing, visa workflows, and government approvals.',
    ),
    (
        'general',
        'Can I manage my UAE company setup or renewals remotely?',
        'Many initial name reservations, document reviews, and government portal submissions can be coordinated remotely. Certain steps—such as Emirates ID biometrics, medical fitness tests, or bank KYC—may require physical presence.',
    ),
    (
        'general',
        'How do I book a consultation with a Takhlees advisor?',
        'You can submit an enquiry through our Contact page, select your preferred UAE branch, or reach our corporate desk directly by phone or WhatsApp. An advisor reviews your activity and responds with clear next steps.',
    ),

    # COMPANY SETUP (6)
    (
        'company-setup',
        'What is the difference between Mainland and Free Zone company formation?',
        'Mainland companies (licensed by ADDED or DET) can trade directly across the UAE local market and bid on government tenders. Free Zone entities operate within designated zones with sector benefits and specific local trade rules.',
    ),
    (
        'company-setup',
        'How long does it take to obtain a UAE trade licence?',
        'Timelines depend on your jurisdiction, legal structure, business activity, and external approvals. Standard commercial activities with complete documents progress faster than regulated sectors like healthcare or industrial operations.',
    ),
    (
        'company-setup',
        'What documents are required to establish a company in the UAE?',
        'You typically need shareholder and manager passport copies, Emirates ID or visa copies (if resident), proposed trade names, activity details, and a registered lease or flexi-desk contract. Corporate shareholders require attested filings.',
    ),
    (
        'company-setup',
        'Can foreigners own 100% of a company in the UAE?',
        'Yes, 100% foreign ownership is permitted across UAE Free Zones and for most commercial and industrial Mainland activities. Certain strategic or regulated sectors may carry specific local conditions set by the economic department.',
    ),
    (
        'company-setup',
        'How much does it cost to establish a company in the UAE?',
        'Setup costs depend on the emirate, Mainland versus Free Zone jurisdiction, office type, visa quota, and external approvals. We provide a transparent, itemized authority fee breakdown tailored to your exact activity.',
    ),
    (
        'company-setup',
        'Do I need a physical office to get a UAE trade licence?',
        'Office requirements vary by jurisdiction and activity. Many Free Zones and certain Mainland instant-licence packages allow flexi-desks or virtual spaces initially, while operational activities and higher visa quotas require a leased office.',
    ),

    # PRO SERVICES (6)
    (
        'pro-services',
        'What are PRO services and why does my business need them?',
        'PRO services cover official government liaison with MOHRE, ICP/GDRFA, economic departments, and municipalities. Outsourcing PRO work prevents missed renewals, compliance fines, and administrative delays across your licences and visas.',
    ),
    (
        'pro-services',
        'What government documentation services does Takhlees provide?',
        'We handle trade licence renewals and amendments, establishment cards, MOHRE labour files, employment and family visas, Emirates ID typing, medical scheduling, and DOH healthcare licensing on a per-task or retainer basis.',
    ),
    (
        'pro-services',
        'Can Takhlees manage document attestation and government approvals?',
        'Yes. We coordinate notary, embassy, and UAE Ministry of Foreign Affairs (MOFAIC) attestations alongside certified Arabic legal translation and external ministry approvals, verifying every step to prevent submission rejections.',
    ),
    (
        'pro-services',
        'Does Takhlees offer ongoing monthly PRO support for companies?',
        'Yes. Businesses can choose per-transaction PRO assistance or ongoing corporate support for recurring trade licence renewals, MOHRE labour updates, establishment card renewals, and employee visa tracking.',
    ),
    (
        'pro-services',
        'Can Takhlees assist with UAE trade licence amendments and renewals?',
        'Yes. We coordinate annual trade licence renewals as well as licence amendments—including activity additions, manager updates, share transfers, and address changes—subject to the relevant economic department or Free Zone authority.',
    ),
    (
        'pro-services',
        'Can Takhlees help open or renew a company establishment card?',
        'Yes. We manage new immigration establishment card applications, annual renewals, and authorized signatory updates with ICP and GDRFA so your company can sponsor employees and keep labour quotas active.',
    ),

    # VISAS (6)
    (
        'visas',
        'Can Takhlees assist with UAE visa processing and renewals?',
        'Yes. We manage investor, employment, and family residence visa applications and renewals through ICP and GDRFA—covering entry permits, status changes, medical fitness bookings, Emirates ID typing, and residence stamping.',
    ),
    (
        'visas',
        'What documents are required for UAE visa applications?',
        'Applications generally require a valid passport, ICP-compliant photo, and active trade licence or establishment card for corporate visas, or attested marriage/birth certificates, tenancy contract, and income proof for family sponsorship.',
    ),
    (
        'visas',
        'Can businesses obtain employment visas for their employees?',
        'Yes. Companies with an active trade licence, establishment card, and MOHRE or Free Zone labour quota can sponsor staff. Takhlees manages quota requests, offer letters, labour contracts, and complete onboarding.',
    ),
    (
        'visas',
        'Can I sponsor my spouse and children for a UAE residence visa?',
        'Eligible UAE residents, investors, and employees who meet minimum income and registered tenancy criteria can sponsor their spouse and children. Exact eligibility and document requirements are set by ICP or GDRFA.',
    ),
    (
        'visas',
        'What happens during a UAE residence visa renewal?',
        'Visa renewal typically includes updating medical fitness results, renewing Emirates ID registration, verifying valid health insurance and sponsor licence status, and submitting the renewal application through ICP or GDRFA before expiry.',
    ),
    (
        'visas',
        'Does Takhlees assist with UAE Golden Visa applications?',
        'Yes. We assess eligibility across investor, specialized talent, executive, and property categories, prepare attested supporting documents, and coordinate nomination and residency issuance through ICP or GDRFA.',
    ),

    # DOCUMENTATION (6)
    (
        'documentation',
        'What is document attestation?',
        'Document attestation officially verifies the authenticity of signatures and seals so foreign or local documents are accepted by UAE ministries, courts, and immigration. Foreign documents require home-country, UAE Embassy, and MOFAIC attestation.',
    ),
    (
        'documentation',
        'Which documents require government attestation?',
        'Common personal documents include university degrees (for skilled visas or licensing), marriage certificates, and birth certificates. Corporate documents often include Certificates of Incorporation, Memoranda of Association, and Powers of Attorney.',
    ),
    (
        'documentation',
        'Can Takhlees assist with Arabic typing and official submissions?',
        'Yes. UAE portals, courts, and ministries require accurate official Arabic forms and legal drafts. Takhlees provides certified Arabic typing, government application preparation, and direct portal submissions across the UAE.',
    ),
    (
        'documentation',
        'What is the difference between certified translation and MOFAIC attestation?',
        'Certified legal translation converts a document into official Arabic or English by a Ministry of Justice-licensed translator, whereas MOFAIC attestation verifies the authenticity of official stamps and signatures for UAE legal recognition.',
    ),
    (
        'documentation',
        'Can Takhlees coordinate notarization and POA documentation in the UAE?',
        'Yes. We assist with preparing and typing Arabic or bilingual Powers of Attorney, board resolutions, and Memoranda of Association for UAE notary public appointments, alongside required pre-checks and supporting filings.',
    ),
    (
        'documentation',
        'How long does MOFAIC attestation take in the UAE?',
        'Standard MOFAIC attestation inside the UAE typically completes within a few working days once prior home-country and UAE Embassy stamps are in place. We verify every prior seal before submission to avoid delays.',
    ),
]


class Command(BaseCommand):
    help = 'Seed default UAE FAQ categories (5) and FAQ items (6 per category = 30 total).'

    def handle(self, *args, **options):
        cat_map: dict[str, FaqCategory] = {}
        for cat_data in SEED_CATEGORIES:
            cat, created = FaqCategory.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'label': cat_data['label'],
                    'icon_key': cat_data['icon_key'],
                    'display_order': cat_data['display_order'],
                    'is_active': True,
                },
            )
            cat_map[cat.slug] = cat
            if created:
                self.stdout.write(f'Created FAQ category: {cat.label}')

        created_items = 0
        order_counter: dict[str, int] = {}
        for cat_slug, question, answer in SEED_ITEMS:
            cat = cat_map[cat_slug]
            order_counter[cat_slug] = order_counter.get(cat_slug, 0) + 1
            _, created = FaqItem.objects.get_or_create(
                category=cat,
                question=question,
                defaults={
                    'answer': answer,
                    'display_order': order_counter[cat_slug],
                    'is_active': True,
                },
            )
            if created:
                created_items += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'FAQ seed complete: {len(cat_map)} categories, {created_items} new items created '
                f'({FaqItem.objects.count()} total in DB).'
            )
        )
