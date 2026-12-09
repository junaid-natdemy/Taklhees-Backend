"""
Strict schema registry and validation helpers for the 8-page Content CMS.

Rules enforced here:
1. Every editable text field has an explicit `max_length` so admin edits can
   never break responsive layouts or luxury typography.
2. Defaults match the exact live site copy word-for-word so Admin CMS and
   public pages are 100% synced out of the box.
3. Only foreground/content images are registered in `images`. Background design
   textures, architectural skylines, SVG waves, and decorative overlays are
   intentionally excluded so they remain locked in code.
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any


def _field(
    key: str,
    label: str,
    max_length: int,
    default: Any,
    *,
    field_type: str = 'text',
    required: bool = True,
    hint: str = '',
) -> dict[str, Any]:
    return {
        'key': key,
        'label': label,
        'type': field_type,
        'max_length': max_length,
        'required': required,
        'hint': hint,
        'default': default,
    }


def _repeater(
    key: str,
    label: str,
    max_items: int,
    min_items: int,
    item_fields: list[dict[str, Any]],
    default: list[dict[str, Any]],
    *,
    hint: str = '',
    allow_add_remove: bool = False,
    per_page: int = 0,
    inline_image: bool = False,
    separate_media_section: bool = False,
    aspect_ratio: str = '16/10',
    default_image_src: str = '',
) -> dict[str, Any]:
    return {
        'key': key,
        'label': label,
        'type': 'repeater',
        'max_items': max_items,
        'min_items': min_items,
        'item_fields': item_fields,
        'hint': hint,
        'default': default,
        'allow_add_remove': allow_add_remove,
        'per_page': per_page,
        'inline_image': inline_image,
        'separate_media_section': separate_media_section,
        'aspect_ratio': aspect_ratio,
        'default_image_src': default_image_src,
    }


def _image_slot(
    key: str,
    label: str,
    aspect_ratio: str,
    default_src: str,
    default_alt: str,
    *,
    alt_max_length: int = 140,
    hint: str = '',
) -> dict[str, Any]:
    return {
        'key': key,
        'label': label,
        'aspect_ratio': aspect_ratio,
        'default_src': default_src,
        'default_alt': default_alt,
        'alt_max_length': alt_max_length,
        'hint': hint,
        'default_crop': {'zoom': 1.0, 'focusX': 50, 'focusY': 50},
    }


PAGE_SCHEMAS: list[dict[str, Any]] = [
    # ------------------------------------------------------------------
    # 1. HOME PAGE (/ae) — 12 Sections
    # ------------------------------------------------------------------
    {
        'slug': 'home',
        'title': 'Home Page',
        'route': '/ae',
        'description': 'Primary UAE corporate landing page with 12 editorial sections.',
        'display_order': 1,
        'sections': [
            {
                'section_key': 'hero',
                'title': 'Hero Section',
                'description': 'Top fold headline, trust highlights, certified seal arcs, and primary CTAs. (Skyline & waves are locked design backgrounds.)',
                'display_order': 1,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 42, 'BUSINESS SETUP & PRO SERVICES IN UAE'),
                    _field('headline', 'Main Headline', 64, 'Your Trusted Business Partner in UAE.'),
                    _field(
                        'subtitle',
                        'Supporting Description',
                        140,
                        'Simplifying business setup, PRO services, visa & document clearing in UAE.',
                        field_type='textarea',
                    ),
                    _field('highlight_1', 'Trust Highlight 1', 22, 'Business Setup'),
                    _field('highlight_2', 'Trust Highlight 2', 22, 'PRO Services'),
                    _field('highlight_3', 'Trust Highlight 3', 22, 'Documentation'),
                    _field('primary_cta_label', 'Primary Button Label', 26, 'Get a Consultation'),
                    _field('primary_cta_href', 'Primary Button Link', 80, '/ae/contact', field_type='url'),
                    _field('secondary_cta_label', 'Secondary Button Label', 26, 'Explore Our Services'),
                    _field('secondary_cta_href', 'Secondary Button Link', 80, '/ae/services', field_type='url'),
                    _field('seal_top_arc', 'Seal Top Arc Text', 34, 'EMPOWERING BUSINESSES • UAE'),
                    _field('seal_bottom_arc', 'Seal Bottom Arc Text', 34, '★ 10+ YEARS OF EXCELLENCE ★'),
                ],
                'images': [],
            },
            {
                'section_key': 'impact',
                'title': 'Impact & Milestones',
                'description': 'Section heading and the 5 signature impact cards with foreground imagery.',
                'display_order': 2,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 36, 'Trust • Experience • Results'),
                    _field('title', 'Section Title', 52, 'Our Impact in Numbers'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        'Trusted by thousands of businesses, investors, and families across all seven Emirates.',
                        field_type='textarea',
                    ),
                    _repeater(
                        'metrics',
                        'Impact Metric Cards',
                        max_items=24,
                        min_items=5,
                        allow_add_remove=True,
                        per_page=1,
                        inline_image=True,
                        separate_media_section=True,
                        aspect_ratio='16/10',
                        default_image_src='/images/impact/branches.webp',
                        hint='Edit 1 card at a time using < > arrows, or click + Add Metric Card. Upload card photos in the photo section below.',
                        default=[
                            {
                                'media_key': 'impact_1',
                                'value': '22+',
                                'label': 'Branches',
                                'description': 'Offices across Abu Dhabi, Al Ain, Al Dhafra & Fujairah',
                                'highlight_tag': '22 UAE Service Centers',
                            },
                            {
                                'media_key': 'impact_2',
                                'value': '100+',
                                'label': 'Staff',
                                'description': 'Dedicated specialists at your service',
                                'highlight_tag': 'Dedicated PRO Desk',
                            },
                            {
                                'media_key': 'impact_3',
                                'value': '500+',
                                'label': 'Business Collaborations',
                                'description': 'Trusted partnerships built over the years',
                                'highlight_tag': 'Enterprise & Government Ties',
                            },
                            {
                                'media_key': 'impact_4',
                                'value': '1000+',
                                'label': 'Golden Visas & Trade Licenses',
                                'description': 'Fast-track visa & licence clearing',
                                'highlight_tag': 'Fast-Track Clearing Desk',
                            },
                            {
                                'media_key': 'impact_5',
                                'value': '100K+',
                                'label': 'Happy Customers',
                                'description': 'Individuals & businesses served seamlessly',
                                'highlight_tag': 'Verified Client Satisfaction',
                            },
                        ],
                        item_fields=[
                            _field('media_key', 'Card Key', 60, 'impact_1', field_type='hidden_id'),
                            _field('value', 'Display Number', 12, '20+', hint='Example: 20+, 500+, 100K+'),
                            _field('label', 'Card Title', 36, 'Branches'),
                            _field('description', 'Card Description', 75, 'Offices across the UAE serving you closer'),
                            _field('highlight_tag', 'Highlight Tag', 34, 'All 7 Emirates Network'),
                        ],
                    ),
                    _repeater(
                        'shortcuts',
                        'Quick-Jump Shortcut Buttons (Max 6)',
                        max_items=6,
                        min_items=1,
                        allow_add_remove=True,
                        hint='Choose up to 6 quick-jump pill buttons shown below the carousel and link each to any metric card.',
                        default=[
                            {'label': '22+ Branches', 'target_key': 'impact_1'},
                            {'label': '100+ Staff', 'target_key': 'impact_2'},
                            {'label': '500+ Collaborations', 'target_key': 'impact_3'},
                            {'label': '1000+ Visas & Licenses', 'target_key': 'impact_4'},
                            {'label': '100K+ Customers', 'target_key': 'impact_5'},
                        ],
                        item_fields=[
                            _field('label', 'Button Label', 28, '20+ Branches'),
                            _field('target_key', 'Target Metric Card', 60, 'impact_1', field_type='metric_select'),
                        ],
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'editorial_showcase',
                'title': 'Editorial Showcase',
                'description': 'Corporate overview section, 4 floating service pills, and sculpted foreground consultation photo.',
                'display_order': 3,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 48, 'BUSINESS SETUP & CORPORATE SERVICES IN UAE'),
                    _field('title', 'Section Title', 68, 'Seamless Business Setup and PRO Services in the UAE'),
                    _field(
                        'description',
                        'Description',
                        220,
                        'Takhlees Transactions and Typing SPC - LLC delivers Mainland and Free Zone company formation, trade licensing, document clearing, visa processing and government liaison services across the UAE.',
                        field_type='textarea',
                    ),
                    _field('cta_label', 'Button Label', 26, 'Get a Consultation'),
                    _field('cta_href', 'Button Link', 80, '/ae/contact', field_type='url'),
                    _field('pillar_1', 'Floating Pill 1', 28, 'Business Licensing'),
                    _field('pillar_2', 'Floating Pill 2', 28, 'Government Relations'),
                    _field('pillar_3', 'Floating Pill 3', 28, 'Document Clearance'),
                    _field('pillar_4', 'Floating Pill 4', 28, 'Visa Services'),
                ],
                'images': [
                    _image_slot(
                        'showcase_photo',
                        'Sculpted Showcase Photo',
                        '16/10',
                        '/images/consultation/uae-consultation.webp',
                        'UAE business setup and corporate PRO advisors reviewing company licensing documents with a client',
                    ),
                ],
            },
            {
                'section_key': 'services_header',
                'title': 'Services Section',
                'description': 'Heading, intro copy, and Explore All CTA button for the live Services showcase.',
                'display_order': 4,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'OUR SERVICES'),
                    _field('title', 'Section Title', 60, 'Providing Comprehensive Solutions for Our Clients'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        180,
                        'Takhlees Transactions and Typing SPC - LLC offers licenses, approvals, and documentation for seamless company setup and regulatory support in the UAE.',
                        field_type='textarea',
                    ),
                    _field('cta_label', 'View All CTA Label', 28, 'Explore All Services'),
                    _field('cta_href', 'View All CTA Link', 80, '/ae/services', field_type='url'),
                ],
                'images': [],
            },
            {
                'section_key': 'how_it_works',
                'title': 'How It Works',
                'description': 'Section heading, 3 onboarding steps, and the Personalized Support banner below.',
                'display_order': 5,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'HOW IT WORKS'),
                    _field('title', 'Section Title', 54, 'Three Simple Steps to Grow Your Business'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        150,
                        'A clear, guided process for setting up and growing your business in the UAE.',
                        field_type='textarea',
                    ),
                    _repeater(
                        'steps',
                        'Process Steps',
                        max_items=3,
                        min_items=3,
                        default=[
                            {
                                'number': '01',
                                'title': 'Choose Your Business Activity',
                                'description': 'Select your UAE business activity, reserve a trade name and secure licensing.',
                            },
                            {
                                'number': '02',
                                'title': 'Complete Your Documentation',
                                'description': 'We manage attestations, typing, ministry approvals and government submissions.',
                            },
                            {
                                'number': '03',
                                'title': 'Launch with Confidence',
                                'description': 'Establish your company with ongoing PRO, visa renewal and compliance support.',
                            },
                        ],
                        item_fields=[
                            _field('number', 'Step Number', 4, '01'),
                            _field('title', 'Step Title', 40, 'Choose Your Business Activity'),
                            _field('description', 'Step Description', 110, 'Select your UAE business activity, reserve a trade name and secure licensing.'),
                        ],
                    ),
                    _field('banner_eyebrow', 'Support Banner Eyebrow', 32, 'PERSONALIZED SUPPORT'),
                    _field('banner_title', 'Support Banner Headline', 60, 'Your next step starts with the right guidance.'),
                    _field(
                        'banner_subtitle',
                        'Support Banner Subtitle',
                        120,
                        'Speak with a Takhlees consultant about your UAE business requirements.',
                    ),
                    _field('banner_cta_label', 'Support Banner Button Label', 28, 'Talk to a Consultant'),
                    _field('banner_cta_href', 'Support Banner Button Link', 80, '/ae/contact', field_type='url'),
                ],
                'images': [],
            },
            {
                'section_key': 'consultation_partners',
                'title': 'Consultation & Government Partners',
                'description': 'Appointment section, foreground consultation photo, and UAE Authorities strip heading.',
                'display_order': 6,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 36, 'CONSULTATION'),
                    _field('title', 'Section Title', 54, 'Make an Appointment with Our Consultant'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        'Get expert guidance for your business setup, documentation and PRO service needs in the UAE.',
                        field_type='textarea',
                    ),
                    _field('partners_heading', 'Government Partners Strip Heading', 48, 'UAE AUTHORITIES & GOVERNMENT PORTALS'),
                ],
                'images': [
                    _image_slot(
                        'consultation_photo',
                        'Consultation Feature Photo',
                        '16/10',
                        '/images/consultation/uae-consultation.webp',
                        'UAE corporate business setup consultant meeting with clients in Abu Dhabi office',
                    ),
                ],
            },
            {
                'section_key': 'testimonials_header',
                'title': 'Testimonials Header',
                'description': 'Section heading and subtitle above verified client reviews.',
                'display_order': 7,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 40, 'REAL EXPERIENCES • REAL TRUST'),
                    _field('title', 'Section Title', 54, 'Trusted by Businesses Across the UAE.'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        'Discover why businesses and individuals trust Takhlees for their business setup, documentation and PRO service needs.',
                        field_type='textarea',
                    ),
                    _field(
                        'marquee_speed',
                        'Review Loop Scroll Speed',
                        4,
                        '34',
                        field_type='range',
                        hint='Adjust vertical scroll speed of the 3 review columns (15 = Slow & Gentle, 34 = Balanced Default, 80 = Fast).',
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'leadership_insights',
                'title': 'Leadership Insights',
                'description': 'Header copy plus executive quotes and portraits for CEO and Managing Director.',
                'display_order': 8,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'LEADERSHIP INSIGHTS'),
                    _field('title', 'Section Title', 48, 'Voices That Drive Takhlees'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        'Perspectives from our leadership on our vision, values, and commitment to business success in the UAE.',
                        field_type='textarea',
                    ),
                    _repeater(
                        'leaders',
                        'Leadership Profiles',
                        max_items=2,
                        min_items=2,
                        default=[
                            {
                                'name': 'Mr. Sadique Manalaya',
                                'role': 'Chief Executive Officer (CEO)',
                                'quote': 'Innovation and dedication drive Takhlees Business to deliver the best solutions for our clients. Our team is committed to excellence, ensuring that your journey with us is smooth, efficient, and impactful.',
                            },
                            {
                                'name': 'Mr. Ramshad Ashraf',
                                'role': 'Managing Director (MD)',
                                'quote': 'At Takhlees Business, our mission is to empower businesses and individuals by simplifying complex processes. We believe in building long-lasting relationships with our clients through trust, professionalism, and exceptional service. Together, we create a pathway to success!',
                            },
                        ],
                        item_fields=[
                            _field('name', 'Leader Name', 40, 'Mr. Sadique Manalaya'),
                            _field('role', 'Role / Title', 45, 'Chief Executive Officer (CEO)'),
                            _field('quote', 'Leadership Quote', 290, 'Innovation and dedication drive Takhlees Business...', field_type='textarea'),
                        ],
                    ),
                ],
                'images': [
                    _image_slot('leader_1_portrait', 'CEO Portrait', '3/4', '/images/leadership/sadique-manalaya-portrait.webp', 'Mr. Sadique Manalaya, Chief Executive Officer (CEO) of Takhlees Business'),
                    _image_slot('leader_2_portrait', 'MD Portrait', '3/4', '/images/leadership/ramshad-ashraf-portrait.webp', 'Mr. Ramshad Ashraf, Managing Director (MD) of Takhlees Business'),
                ],
            },
            {
                'section_key': 'blog_header',
                'title': 'Blog Showcase Header',
                'description': 'Section heading, subtitle, and Show All Articles CTA button.',
                'display_order': 9,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'THE TAKHLEES JOURNAL'),
                    _field('title', 'Section Title', 54, 'Insights That Move Business Forward'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        'Explore valuable resources and the latest updates about Takhlees, UAE business setup, trade licensing and compliance.',
                        field_type='textarea',
                    ),
                    _field('cta_label', 'Button Label', 24, 'Show All Articles'),
                    _field('cta_href', 'Button Link', 80, '/ae/blog', field_type='url'),
                ],
                'images': [],
            },
            {
                'section_key': 'faq',
                'title': 'Frequently Asked Questions',
                'description': 'FAQ intro copy and the Still Have a Question? consultation glass card.',
                'display_order': 10,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'FREQUENTLY ASKED QUESTIONS'),
                    _field('title', 'Section Title', 72, 'Everything You Need to Know About Doing Business in the UAE.'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        'Find answers to common questions about UAE company formation, trade licensing, PRO services, visas and government documentation.',
                        field_type='textarea',
                    ),
                    _field('card_title', 'Consultation Card Title', 38, 'Still Have a Question?'),
                    _field(
                        'card_subtitle',
                        'Consultation Card Description',
                        140,
                        'Get expert guidance from our Takhlees consultants and make your UAE business journey simple and hassle-free.',
                        field_type='textarea',
                    ),
                    _field('card_cta_label', 'Consultation Card Button', 28, 'Talk to a Consultant'),
                    _field('card_cta_href', 'Consultation Card Link', 80, '/ae/contact', field_type='url'),
                    _field('benefit_1', 'Card Benefit 1', 22, 'Quick Response'),
                    _field('benefit_2', 'Card Benefit 2', 22, '100% Compliant'),
                    _field('benefit_3', 'Card Benefit 3', 22, 'Expert Support'),
                ],
                'images': [],
            },
            {
                'section_key': 'contact',
                'title': 'Home Contact Section',
                'description': 'Contact heading, emerald address/email/phone card, and enquiry form card labels.',
                'display_order': 11,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'GET IN TOUCH'),
                    _field('title', 'Section Title', 50, "Let's Have a Conversation"),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        "We're open to talking to good people. Just say hello, and we'll start productive cooperation. Start your own success story.",
                        field_type='textarea',
                    ),
                    _field('address_title', 'Address Heading', 20, 'Address'),
                    _field('address_line_1', 'Address Line 1', 45, 'Office M03, Abu Dhabi'),
                    _field('address_line_2', 'Address Line 2', 55, 'United Arab Emirates'),
                    _field('address_link_label', 'Map Link Label', 20, 'See Map'),
                    _field('email_title', 'Email Heading', 20, 'Email'),
                    _field('email', 'Display Email', 60, 'Info@takhleesbusiness.com'),
                    _field('email_link_label', 'Email Link Label', 20, 'Say Hello'),
                    _field('phone_title', 'Phone Heading', 20, 'Phone'),
                    _field('phone', 'Display Phone', 28, '+971 56 909 0021'),
                    _field('phone_link_label', 'Phone Link Label', 20, 'Call Now'),
                    _field('form_title', 'Form Heading', 42, "We'd love to hear from you"),
                    _field('submit_label', 'Submit Button Label', 24, 'Send Message'),
                ],
                'images': [],
            },
            {
                'section_key': 'business_briefing',
                'title': 'Business Briefing Newsletter',
                'description': 'Left editorial highlights + right glass subscription card copy and placeholder.',
                'display_order': 12,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 36, 'THE TAKHLEES BUSINESS BRIEFING'),
                    _field('title', 'Section Title', 54, 'Stay Ahead. Stay Informed.'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        'Get the latest UAE business insights, regulatory updates and practical guidance delivered straight to your inbox.',
                        field_type='textarea',
                    ),
                    _field('highlight_1', 'Highlight Item 1', 26, 'Regulatory Updates'),
                    _field('highlight_2', 'Highlight Item 2', 26, 'Business Insights'),
                    _field('highlight_3', 'Highlight Item 3', 26, 'Policy Changes'),
                    _field('card_title', 'Card Title', 44, 'Subscribe to Our Business Briefing'),
                    _field(
                        'card_subtitle',
                        'Card Subtitle',
                        110,
                        'Your curated update on UAE business, compliance and opportunities.',
                    ),
                    _field('placeholder', 'Email Input Placeholder', 42, 'Enter your business email address'),
                    _field('cta_label', 'Subscribe Button Label', 30, 'Subscribe to the Briefing'),
                    _field('privacy_note', 'Privacy Trust Note', 60, 'No spam. Just relevant UAE business updates.'),
                ],
                'images': [],
            },
        ],
    },
    # ------------------------------------------------------------------
    # 2. ABOUT US PAGE (/ae/about) — 6 Sections
    # ------------------------------------------------------------------
    {
        'slug': 'about',
        'title': 'About Us',
        'route': '/ae/about',
        'description': 'Corporate heritage, mission, differentiators, milestones, and UAE presence.',
        'display_order': 2,
        'sections': [
            {
                'section_key': 'hero',
                'title': 'About Hero',
                'description': 'Opening headline and mission summary on About Us.',
                'display_order': 1,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'ABOUT TAKHLEES'),
                    _field('title', 'Hero Title', 56, 'A Trusted Partner in the UAE'),
                    _field(
                        'subtitle',
                        'Hero Subtitle',
                        170,
                        'Empowering businesses and investors with comprehensive setup, PRO and documentation support across the UAE since 2010.',
                        field_type='textarea',
                    ),
                ],
                'images': [
                    _image_slot(
                        'hero_photo',
                        'About Hero Arch Photo',
                        '16/10',
                        '/images/abu-dhabi/abu-dhabi-arch-golden-hour.webp',
                        'Golden-hour view of the Abu Dhabi Corniche skyline, Etihad Towers, and waterfront framed through a UAE mashrabiya stone arch',
                    ),
                ],
            },
            {
                'section_key': 'who_we_are',
                'title': 'Who We Are',
                'description': 'Company overview narrative and foreground office consultation photo.',
                'display_order': 2,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'WHO WE ARE'),
                    _field('title', 'Section Title', 56, 'More Than Services. A Partner in Your Business Journey.'),
                    _field(
                        'body',
                        'Overview Copy',
                        260,
                        'Founded in 2010, Takhlees Transactions and Typing SPC - LLC operates 22 UAE branches across Abu Dhabi, Al Ain, Al Dhafra, and Fujairah with MOHRE Tasheel, Tawjeeh, and corporate PRO excellence.',
                        field_type='textarea',
                    ),
                ],
                'images': [
                    _image_slot('office_photo', 'Office Consultation Photo', '16/10', '/images/consultation/uae-consultation.webp', 'UAE corporate business consultation meeting in a bright modern office'),
                ],
            },
            {
                'section_key': 'what_sets_us_apart',
                'title': 'What Sets Us Apart',
                'description': 'Header copy and the 4 ascending liquid-glass pillars.',
                'display_order': 3,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'WHAT SETS US APART'),
                    _field('title', 'Section Title', 58, 'Beyond Business Services. Built Around Your Success.'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        170,
                        'More than paperwork and processes, we bring UAE expertise, personalized support and a long-term commitment to your business journey.',
                        field_type='textarea',
                    ),
                    _repeater(
                        'pillars',
                        'Differentiation Pillars',
                        max_items=4,
                        min_items=4,
                        hint='4 fixed ascending architectural pillars matched to the 3D wave curve.',
                        default=[
                            {
                                'title_line_1': 'UAE Market',
                                'title_line_2': 'Knowledge',
                                'description': 'A deep understanding of the UAE business environment, regulations and opportunities.',
                            },
                            {
                                'title_line_1': 'Comprehensive',
                                'title_line_2': 'Support',
                                'description': 'End-to-end assistance from business setup to PRO and essential documentation.',
                            },
                            {
                                'title_line_1': 'Client-Focused',
                                'title_line_2': 'Approach',
                                'description': 'Solutions tailored to your business goals, industry and requirements.',
                            },
                            {
                                'title_line_1': 'Long-Term',
                                'title_line_2': 'Relationships',
                                'description': 'A commitment to lasting partnerships built on trust, reliability and continued support.',
                            },
                        ],
                        item_fields=[
                            _field('title_line_1', 'Pillar Title Line 1', 20, 'UAE Market'),
                            _field('title_line_2', 'Pillar Title Line 2', 20, 'Knowledge'),
                            _field('description', 'Pillar Description', 110, 'A deep understanding of the UAE business environment, regulations and opportunities.', field_type='textarea'),
                        ],
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'our_story',
                'title': 'Our Story & Journey',
                'description': 'Journey introduction copy, milestone chapters (add/edit 3–8), and separate chapter photos.',
                'display_order': 4,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'OUR STORY & JOURNEY'),
                    _field('title', 'Section Title', 50, 'A Journey Built on Trust.'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        170,
                        'From a focused beginning to a growing presence across the UAE, our journey reflects a commitment to helping businesses move forward with confidence.',
                        field_type='textarea',
                    ),
                    _repeater(
                        'chapters',
                        'Journey Chapters',
                        max_items=8,
                        min_items=3,
                        allow_add_remove=True,
                        per_page=1,
                        inline_image=True,
                        separate_media_section=True,
                        aspect_ratio='4/3',
                        default_image_src='/images/about/journey-2010-beginning.webp',
                        hint='Edit 1 chapter at a time using < > arrows, or add new milestone chapters (up to 8). Upload chapter photos below.',
                        default=[
                            {
                                'media_key': 'chapter_1',
                                'year': '2010',
                                'title': 'The Beginning',
                                'description': 'Takhlees was established with a simple goal — to support businesses in the UAE.',
                            },
                            {
                                'media_key': 'chapter_2',
                                'year': '2015',
                                'title': 'Steady Growth',
                                'description': 'Expanded our service portfolio and built long-term relationships with clients.',
                            },
                            {
                                'media_key': 'chapter_3',
                                'year': '2020',
                                'title': 'Greater Reach',
                                'description': 'Strengthened our presence and continued supporting businesses across the UAE.',
                            },
                            {
                                'media_key': 'chapter_4',
                                'year': 'Today',
                                'title': 'A Trusted Partner',
                                'description': 'Supporting entrepreneurs, investors and businesses with comprehensive UAE business services.',
                            },
                        ],
                        item_fields=[
                            _field('media_key', 'Chapter Key', 60, 'chapter_1', field_type='hidden_id'),
                            _field('year', 'Year / Period', 12, '2010'),
                            _field('title', 'Chapter Title', 36, 'The Beginning'),
                            _field('description', 'Chapter Narrative', 135, 'Takhlees was established with a simple goal — to support businesses in the UAE.', field_type='textarea'),
                        ],
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'trust_recognition',
                'title': 'Trust & Recognition',
                'description': 'Accreditation and authority partnerships header.',
                'display_order': 5,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'TRUST & RECOGNITION'),
                    _field('title', 'Section Title', 50, 'Proof Behind Every Promise'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        170,
                        'Our commitments are backed by regulatory approvals, industry affiliations, and strong, long-standing relationships across the UAE.',
                        field_type='textarea',
                    ),
                    _field(
                        'show_section',
                        'Show Section on Live Website',
                        10,
                        'true',
                        field_type='toggle',
                        required=False,
                        hint='Turn off to hide the Proof Behind Every Promise section on /ae/about.',
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'uae_within_reach',
                'title': 'UAE Within Reach CTA',
                'description': 'Closing call-to-action banner.',
                'display_order': 6,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'YOUR NEXT CHAPTER'),
                    _field('title', 'Section Title', 54, 'Your UAE Business Journey Starts Here.'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        170,
                        'From your first business decision to establishing your presence in the UAE, Takhlees is here to help you move forward with clarity and confidence.',
                        field_type='textarea',
                    ),
                    _field('cta_label', 'Button Label', 26, 'Speak With Our Team'),
                ],
                'images': [],
            },
        ],
    },
    # ------------------------------------------------------------------
    # 3. SERVICES PAGE (/ae/services)
    # ------------------------------------------------------------------
    {
        'slug': 'services',
        'title': 'Services Page',
        'route': '/ae/services',
        'description': 'Corporate services catalog hero copy & CTAs. (SEO and Dubai skyline design sync automatically.)',
        'display_order': 3,
        'sections': [
            {
                'section_key': 'hero',
                'title': 'Services Hero & Intro',
                'description': 'Editorial eyebrow, headline, highlighted word, description, and CTA buttons for /ae/services. SEO tags sync automatically from this copy.',
                'display_order': 1,
                'fields': [
                    _field(
                        'eyebrow',
                        'Eyebrow Label',
                        30,
                        'OUR SERVICES',
                        required=False,
                        hint='Optional uppercase label shown above the hero headline. Clear to hide.',
                    ),
                    _field(
                        'title',
                        'Hero Heading',
                        44,
                        'Explore Our',
                        hint='Primary serif headline before the highlighted emerald word.',
                    ),
                    _field(
                        'highlighted_word',
                        'Highlighted Word',
                        28,
                        'Services',
                        required=False,
                        hint='Italic emerald word accented with the champagne-gold underline. Clear to omit.',
                    ),
                    _field(
                        'subtitle',
                        'Supporting Description',
                        200,
                        'A comprehensive range of business, licensing and government services to help you establish, operate and grow in the UAE.',
                        field_type='textarea',
                    ),
                    _field('primary_cta_label', 'Primary CTA Label', 34, 'Browse Service Categories'),
                    _field(
                        'primary_cta_href',
                        'Primary CTA Destination',
                        140,
                        '#service-categories',
                        field_type='url',
                        hint='Default #service-categories smoothly scrolls to the Service Categories section.',
                    ),
                    _field('secondary_cta_label', 'Secondary CTA Label', 34, 'Talk to a Consultant'),
                    _field(
                        'secondary_cta_href',
                        'Secondary CTA Destination',
                        140,
                        '/ae/contact',
                        field_type='url',
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'categories_header',
                'title': 'Service Categories Directory Header',
                'description': 'Section 02 heading copy above the 16-category UAE directory grid (category cards & service counts are managed in the Services database module).',
                'display_order': 2,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 36, 'OUR SERVICE CATEGORIES'),
                    _field('title', 'Section Title', 54, 'Explore Our Business Services'),
                    _field(
                        'subtitle',
                        'Supporting Description',
                        190,
                        'From company formation and government approvals to visas, documentation and corporate support, explore the services available through Takhlees.',
                        field_type='textarea',
                    ),
                ],
                'images': [],
            },
        ],
    },
    # ------------------------------------------------------------------
    # 4. BRANCHES PAGE (/ae/branches)
    # ------------------------------------------------------------------
    {
        'slug': 'branches',
        'title': 'Branches Page',
        'route': '/ae/branches',
        'description': 'UAE branch network hero, featured showcase header, and directory copy.',
        'display_order': 4,
        'sections': [
            {
                'section_key': 'hero',
                'title': 'Branches Hero',
                'description': 'Top hero headline and intro for the UAE branch network.',
                'display_order': 1,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'UAE NETWORK'),
                    _field('title', 'Hero Headline', 54, 'Find Your Nearest Takhlees Branch'),
                    _field(
                        'subtitle',
                        'Hero Subtitle',
                        170,
                        'Explore Takhlees branches and connect with the branch that works best for you.',
                        field_type='textarea',
                    ),
                    _field('cta_label', 'Button Label', 24, 'Explore Directory'),
                ],
                'images': [],
            },
            {
                'section_key': 'featured_experience',
                'title': 'Featured Branches Header',
                'description': 'Header copy above the featured branches carousel (branch cards come from Branches module).',
                'display_order': 2,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'FEATURED BRANCH EXPERIENCE'),
                    _field('title', 'Section Title', 50, 'Explore Our Key Branches'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        150,
                        'Take a closer look at selected Takhlees locations and discover the people and places behind our branch network.',
                        field_type='textarea',
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'directory_header',
                'title': 'Branch Directory Header',
                'description': 'Header copy for the full branch directory.',
                'display_order': 3,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'OUR BRANCHES'),
                    _field('title', 'Section Title', 48, 'Explore All Takhlees Branches'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        'Browse our complete network and find the location that best suits your needs.',
                        field_type='textarea',
                    ),
                ],
                'images': [],
            },
        ],
    },
    # ------------------------------------------------------------------
    # 5. GALLERY PAGE (/ae/gallery)
    # ------------------------------------------------------------------
    {
        'slug': 'gallery',
        'title': 'Gallery Page',
        'route': '/ae/gallery',
        'description': 'Takhlees editorial gallery hero (both scroll stages) and exhibition header.',
        'display_order': 5,
        'sections': [
            {
                'section_key': 'hero',
                'title': 'Gallery Hero (2 Scroll Stages)',
                'description': 'Opening fold ("Inside the World of Takhlees") and scrolled spread ("Moments That Shape Our Story").',
                'display_order': 1,
                'fields': [
                    _field('initial_eyebrow', 'Opening Stage Eyebrow', 36, 'TAKHLEES GALLERY · UAE'),
                    _field('initial_headline', 'Opening Stage Headline', 48, 'Inside the World of Takhlees'),
                    _field(
                        'initial_subheadline',
                        'Opening Stage Subtitle',
                        150,
                        'A curated visual archive of our people, milestones, and landmark moments.',
                        field_type='textarea',
                    ),
                    _field('scroll_hint', 'Scroll Hint Label', 28, 'SCROLL TO EXPLORE'),
                    _field('eyebrow', 'Expanded Stage Eyebrow', 36, 'THE TAKHLEES JOURNAL'),
                    _field('title', 'Expanded Stage Headline', 48, 'Moments That Shape Our Story'),
                    _field(
                        'subtitle',
                        'Expanded Stage Subtitle',
                        150,
                        'People, milestones and moments from across our journey.',
                        field_type='textarea',
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'exhibition_header',
                'title': 'Exhibition Header',
                'description': 'Section heading above the curated photo grid (albums come from Gallery module).',
                'display_order': 2,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'THE TAKHLEES GALLERY'),
                    _field('title', 'Section Title', 48, 'Our Journey in Pictures'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        150,
                        'People, events, achievements and the moments that define Takhlees.',
                        field_type='textarea',
                    ),
                ],
                'images': [],
            },
        ],
    },
    # ------------------------------------------------------------------
    # 6. CAREER PAGE (/ae/career) — 2 Sections
    # ------------------------------------------------------------------
    {
        'slug': 'career',
        'title': 'Career Page',
        'route': '/ae/career',
        'description': 'Career hero, team value pillars, and current opportunities directory.',
        'display_order': 6,
        'sections': [
            {
                'section_key': 'hero',
                'title': 'Career Hero & Value Pillars',
                'description': 'Hero eyebrow, headline, subtitle, CTAs, 3 team highlight pillars, and office skyline image.',
                'display_order': 1,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 40, 'CAREER AT TAKHLEES'),
                    _field('title', 'Page Headline', 60, 'Build Your Career with Takhlees'),
                    _field(
                        'subtitle',
                        'Page Subtitle',
                        220,
                        'Grow your career with a trusted UAE business consultancy. Join a team helping businesses and people succeed across the UAE.',
                        field_type='textarea',
                    ),
                    _field('primary_cta_label', 'Primary Button Label', 35, 'Explore Openings'),
                    _field('secondary_cta_label', 'Secondary Button Label', 35, 'Life at Takhlees'),
                    _field('pillar_1_title', 'Pillar 1 Title', 30, 'Growing Team'),
                    _field('pillar_1_subtitle', 'Pillar 1 Subtitle', 40, 'Talented & Diverse'),
                    _field('pillar_2_title', 'Pillar 2 Title', 30, 'Career Growth'),
                    _field('pillar_2_subtitle', 'Pillar 2 Subtitle', 40, 'Learn & Advance'),
                    _field('pillar_3_title', 'Pillar 3 Title', 30, 'Meaningful Work'),
                    _field('pillar_3_subtitle', 'Pillar 3 Subtitle', 40, 'Real UAE Impact'),
                ],
                'images': [
                    _image_slot(
                        'hero_office_skyline',
                        'Career Hero Office & Skyline Photo',
                        '16/9',
                        '/images/career/career-office-skyline.webp',
                        'Modern Dubai corporate office overlooking the Burj Khalifa skyline',
                    ),
                ],
            },
            {
                'section_key': 'opportunities',
                'title': 'Current Career Opportunities',
                'description': 'Open positions directory header and zero-openings fallback callout.',
                'display_order': 2,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 40, 'CURRENT OPENINGS'),
                    _field('title', 'Section Headline', 60, 'Explore Career Opportunities'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        200,
                        'Find the right role for you and be part of a team that drives business success across the UAE.',
                        field_type='textarea',
                    ),
                    _field('empty_title', 'Empty State Title', 50, 'No current openings'),
                    _field(
                        'empty_subtitle',
                        'Empty State Subtitle',
                        240,
                        'We do not have any active published vacancies at the moment. We are always glad to hear from talented UAE business setup, PRO, and advisory professionals for future opportunities.',
                        field_type='textarea',
                    ),
                    _field(
                        'empty_cta_label',
                        'Empty State Button Label',
                        50,
                        'Connect for Future Opportunities',
                    ),
                ],
                'images': [],
            },
        ],
    },
    # ------------------------------------------------------------------
    # 7. BLOG PAGE (/ae/blog) — 3 Sections
    # ------------------------------------------------------------------
    {
        'slug': 'blog',
        'title': 'Blog Page',
        'route': '/ae/blog',
        'description': 'Takhlees Blog hero, Featured Insights spread, and Business Journal archive header.',
        'display_order': 7,
        'sections': [
            {
                'section_key': 'hero',
                'title': 'Blog Hero Intro',
                'description': 'Initial hero headline, summary, and scroll prompt above the 3-card stack.',
                'display_order': 1,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'TAKHLEES BLOG'),
                    _field('title', 'Hero Headline', 54, 'UAE Business Insights & Updates'),
                    _field(
                        'subtitle',
                        'Hero Subtitle',
                        170,
                        'Expert guides, regulatory updates and practical insights to help you start, operate and grow your business in the UAE.',
                        field_type='textarea',
                    ),
                    _field('scroll_prompt', 'Scroll Prompt Label', 36, 'Scroll to Explore Insights'),
                ],
                'images': [],
            },
            {
                'section_key': 'featured_insights',
                'title': 'Featured Insights Section',
                'description': 'Expanded header revealed as the 3 featured blog cards fan out side by side.',
                'display_order': 2,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'CURATED SELECTION'),
                    _field('title', 'Section Title', 48, 'Featured Insights'),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        'Essential regulatory briefings, licensing roadmaps and advisory guides from our specialists.',
                        field_type='textarea',
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'journal_archive',
                'title': 'Business Journal (Listed Articles)',
                'description': 'Masthead, search placeholder, and empty-state copy for the full article directory.',
                'display_order': 3,
                'fields': [
                    _field('publication_label', 'Left Publication Label', 42, 'THE TAKHLEES BUSINESS PUBLICATION'),
                    _field('title', 'Masthead Title', 42, 'Business Journal'),
                    _field('subtitle', 'Masthead Subtitle', 80, 'UAE BUSINESS INSIGHTS · REGULATIONS · LICENSING · COMPLIANCE'),
                    _field('tagline', 'Right Tagline', 50, 'Insights for Doing Business in the UAE'),
                    _field('search_placeholder', 'Search Input Placeholder', 40, 'Search articles...'),
                    _field('empty_title', 'Empty Results Title', 48, 'No matching articles found'),
                    _field('empty_subtitle', 'Empty Results Subtitle', 110, 'Try clearing your search query or selecting a different category.'),
                ],
                'images': [],
            },
        ],
    },
    # ------------------------------------------------------------------
    # 8. CONTACT PAGE (/ae/contact)
    # ------------------------------------------------------------------
    {
        'slug': 'contact',
        'title': 'Contact Page',
        'route': '/ae/contact',
        'description': 'Contact page hero and corporate advisory desk details.',
        'display_order': 8,
        'sections': [
            {
                'section_key': 'hero',
                'title': 'Contact Hero',
                'description': 'Top headline and intro on the Contact page.',
                'display_order': 1,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, 'GET IN TOUCH / TAKHLEES UAE'),
                    _field('title', 'Hero Headline', 52, "Let's make your next move in the UAE."),
                    _field(
                        'subtitle',
                        'Hero Subtitle',
                        170,
                        "Tell us what you're building. Our team will help you find the right path forward.",
                        field_type='textarea',
                    ),
                ],
                'images': [],
            },
            {
                'section_key': 'contact_details',
                'title': 'Advisory Desk & Form Copy',
                'description': 'Section heading, emerald contact details card, and form CTA copy.',
                'display_order': 2,
                'fields': [
                    _field('eyebrow', 'Eyebrow Label', 34, '02 / ENQUIRE'),
                    _field('title', 'Section Title', 50, "Let's Have a Conversation"),
                    _field(
                        'subtitle',
                        'Section Subtitle',
                        160,
                        "We're open to talking to good people. Just say hello, and we'll start productive cooperation. Start your own success story.",
                        field_type='textarea',
                    ),
                    _field('address_title', 'Address Heading', 20, 'Address'),
                    _field('address_line_1', 'Address Line 1', 45, 'Office M03, Abu Dhabi'),
                    _field('address_line_2', 'Address Line 2', 55, 'United Arab Emirates'),
                    _field('address_link_label', 'Map Link Label', 20, 'See Map'),
                    _field('email_title', 'Email Heading', 20, 'Email'),
                    _field('email', 'Primary Email', 60, 'Info@takhleesbusiness.com'),
                    _field('email_link_label', 'Email Link Label', 20, 'Say Hello'),
                    _field('phone_title', 'Phone Heading', 20, 'Phone'),
                    _field('phone', 'Primary Phone', 28, '+971 56 909 0021'),
                    _field('phone_link_label', 'Phone Link Label', 20, 'Call Now'),
                    _field('form_title', 'Form Heading', 42, "We'd love to hear from you"),
                    _field('submit_label', 'Submit Button Label', 24, 'Send Message'),
                ],
                'images': [],
            },
        ],
    },
]


PAGE_SCHEMA_MAP: dict[str, dict[str, Any]] = {p['slug']: p for p in PAGE_SCHEMAS}


def get_section_schema(page_slug: str, section_key: str) -> dict[str, Any] | None:
    page = PAGE_SCHEMA_MAP.get(page_slug)
    if not page:
        return None
    for section in page['sections']:
        if section['section_key'] == section_key:
            return section
    return None


def get_default_content(section_schema: dict[str, Any]) -> dict[str, Any]:
    return {
        field['key']: deepcopy(field['default'])
        for field in section_schema['fields']
    }


def _validate_scalar_field(
    field: dict[str, Any],
    value: Any,
    error_prefix: str = '',
) -> tuple[Any, dict[str, list[str]]]:
    errors: dict[str, list[str]] = {}
    key = f'{error_prefix}{field["key"]}'
    if value is None:
        value = ''
    if not isinstance(value, str):
        value = str(value)

    trimmed = value.strip()
    if field.get('required', True) and not trimmed:
        errors[key] = [f'{field["label"]} is required.']
        return trimmed, errors

    max_len = field['max_length']
    if len(trimmed) > max_len:
        errors[key] = [
            f'{field["label"]} must be at most {max_len} characters (got {len(trimmed)}).'
        ]
    return trimmed, errors


def validate_section_content(
    page_slug: str,
    section_key: str,
    raw_content: Any,
) -> tuple[dict[str, Any], dict[str, list[str]]]:
    """Validate section content against its fixed-length schema."""
    schema = get_section_schema(page_slug, section_key)
    if not schema:
        return {}, {'section': ['Unknown page or section key.']}
    if not isinstance(raw_content, dict):
        return {}, {'content': ['Content payload must be a JSON object.']}

    cleaned: dict[str, Any] = {}
    errors: dict[str, list[str]] = {}

    for field in schema['fields']:
        key = field['key']
        val = raw_content.get(key, field['default'])

        if field['type'] == 'repeater':
            if not isinstance(val, list):
                errors[key] = [f'{field["label"]} must be a list.']
                continue
            min_items = field.get('min_items', 0)
            max_items = field.get('max_items', 10)
            if len(val) < min_items or len(val) > max_items:
                errors[key] = [
                    f'{field["label"]} must contain between {min_items} and {max_items} items.'
                ]
                continue

            cleaned_items: list[dict[str, Any]] = []
            for idx, item in enumerate(val):
                if not isinstance(item, dict):
                    errors[f'{key}[{idx}]'] = ['Each item must be an object.']
                    continue
                cleaned_item: dict[str, Any] = {}
                for sub_field in field['item_fields']:
                    sub_val, sub_errs = _validate_scalar_field(
                        sub_field,
                        item.get(sub_field['key'], sub_field['default']),
                        error_prefix=f'{key}[{idx}].',
                    )
                    cleaned_item[sub_field['key']] = sub_val
                    errors.update(sub_errs)
                cleaned_items.append(cleaned_item)
            cleaned[key] = cleaned_items
        else:
            scalar_val, scalar_errs = _validate_scalar_field(field, val)
            cleaned[key] = scalar_val
            errors.update(scalar_errs)

    return cleaned, errors


def validate_crop_payload(raw_crop: Any) -> tuple[dict[str, float], dict[str, list[str]]]:
    if not isinstance(raw_crop, dict):
        return {'zoom': 1.0, 'focusX': 50.0, 'focusY': 50.0}, {}

    errors: dict[str, list[str]] = {}
    try:
        zoom = float(raw_crop.get('zoom', 1.0))
        focus_x = float(raw_crop.get('focusX', 50.0))
        focus_y = float(raw_crop.get('focusY', 50.0))
    except (TypeError, ValueError):
        return {}, {'crop': ['Crop zoom, focusX, and focusY must be numbers.']}

    if not (0.5 <= zoom <= 3.0):
        errors['crop.zoom'] = ['Zoom must be between 0.5 and 3.0.']
    if not (0.0 <= focus_x <= 100.0):
        errors['crop.focusX'] = ['focusX must be between 0 and 100.']
    if not (0.0 <= focus_y <= 100.0):
        errors['crop.focusY'] = ['focusY must be between 0 and 100.']

    return {
        'zoom': round(zoom, 3),
        'focusX': round(focus_x, 2),
        'focusY': round(focus_y, 2),
    }, errors
