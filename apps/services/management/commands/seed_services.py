"""Management command to seed all 16 client-approved UAE service categories and their services."""

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.services.models import ServiceCategory, ServiceItem


CATEGORIES_CATALOG = [
    {
        'sequence_number': 1,
        'slug': 'business-setup',
        'name': 'Business Setup, Trade Licences & Corporate PRO Services',
        'short_tab_label': 'Business Setup & PRO',
        'description': 'Company formation, Mainland/Free Zone trade licences, establishment cards, ICV & ISO certifications, and corporate PRO retainers.',
        'icon_name': 'building-2',
        'landmark_motif': 'burj-khalifa',
        'items': [
            {
                'slug': 'company-formation-uae',
                'title': 'Company Formation',
                'authority': 'ADDED / DED / Free Zones',
                'summary': 'End-to-end formation of Mainland, Free Zone, and Offshore entities across Abu Dhabi, Dubai, and the UAE.',
                'deliverables': [
                    'Mainland LLC',
                    'Sole Proprietorship',
                    'Establishment',
                    'Branch Office',
                    'Free Zone Company',
                    'Offshore Company',
                    'Tajer Abu Dhabi License',
                    'Dual License',
                    'Freelancer License',
                    'Initial Approval',
                    'Trade Name Reservation',
                    'MOA / LSA Drafting & Notarization',
                ],
            },
            {
                'slug': 'trade-commercial-industrial-licenses',
                'title': 'Trade, Commercial & Industrial Licenses',
                'authority': 'ADDED / DED / Abu Dhabi Chamber',
                'summary': 'New trade licence issuance, renewals, structural amendments, freezes, and liquidation support.',
                'deliverables': [
                    'New License Issuance',
                    'License Renewal',
                    'License Amendment',
                    'Activity Addition / Removal',
                    'Partner Addition / Removal',
                    'Manager Change',
                    'Trade Name Change',
                    'Location / Address Change',
                    'License Freeze',
                    'License Cancellation / Liquidation',
                    'ADDED / DED Approvals',
                    'Abu Dhabi Chamber of Commerce Membership',
                ],
            },
            {
                'slug': 'corporate-pro-government-relations',
                'title': 'Corporate PRO & Government Relations',
                'authority': 'ICP / MOHRE / ADNOC / Customs',
                'summary': 'Dedicated PRO document clearing, establishment cards, WPS payroll, customs codes, and ADNOC vendor registration.',
                'deliverables': [
                    'Immigration Establishment Card New / Renewal / Update',
                    'MOHRE Labour Establishment Card',
                    'E-Channel Registration',
                    'WPS Payroll Setup',
                    'Document Clearing & Follow-Up',
                    'Government Approvals & NOCs',
                    'Monthly PRO Retainer Packages',
                    'Customs Import / Export Code Registration',
                    'ADNOC Vendor Registration Support',
                ],
            },
            {
                'slug': 'corporate-banking-ip-certifications',
                'title': 'Corporate Banking, IP & Certifications',
                'authority': 'MOE / ICV / ISO',
                'summary': 'KYC banking file readiness, Trademark & Copyright IP filings, ICV certification, ISO, and contractor grading.',
                'deliverables': [
                    'Corporate Bank Account Documentation & KYC Support',
                    'Trademark Registration',
                    'Copyright Registration',
                    'Ministry of Economy Filings',
                    'ICV (In-Country Value) Certificate',
                    'ISO Certification Support',
                    'Company Classification & Contractor Grading',
                ],
            },
        ],
    },
    {
        'sequence_number': 2,
        'slug': 'government-approvals',
        'name': 'External Government & Sectoral Approvals',
        'short_tab_label': 'Sectoral Approvals',
        'description': 'Regulatory permits and sectoral clearances across ADEK, ACTVET, ADFSA, Civil Defense, EAD, TDRA, DCT, and DOH.',
        'icon_name': 'landmark',
        'landmark_motif': 'arch-gateway',
        'items': [
            {
                'slug': 'adek-adec-education-approvals',
                'title': 'ADEK / ADEC Approvals',
                'authority': 'Department of Education & Knowledge',
                'summary': 'Private school, nursery, tutoring institute, teacher, and principal regulatory approvals in Abu Dhabi.',
                'deliverables': [
                    'Private School Registration',
                    'Nursery & Early Learning Center Licensing',
                    'Training & Tutoring Institute Approvals',
                    'Educational Activity Approvals',
                    'Teacher & Principal Approvals',
                    'Curriculum & Fee Modification Applications',
                ],
            },
            {
                'slug': 'actvet-vocational-approvals',
                'title': 'ACTVET Approvals',
                'authority': 'ACTVET Abu Dhabi',
                'summary': 'Vocational and technical training institute licensing and course accreditation clearances.',
                'deliverables': [
                    'Vocational & Training Institute Licensing',
                    'Course Accreditation Support',
                ],
            },
            {
                'slug': 'adfsa-food-agriculture-approvals',
                'title': 'ADFSA Approvals',
                'authority': 'Abu Dhabi Agriculture & Food Safety Authority',
                'summary': 'Food facility permits, safety clearances, import/export, catering, farm, and veterinary approvals.',
                'deliverables': [
                    'Food & Restaurant Facility Permits',
                    'Food Safety Clearances',
                    'Food Import / Export Permits',
                    'Catering Approvals',
                    'Farm, Livestock & Veterinary Permits',
                ],
            },
            {
                'slug': 'civil-defense-adcd-approvals',
                'title': 'Civil Defense / ADCD Approvals',
                'authority': 'Abu Dhabi Civil Defense',
                'summary': 'Commercial, industrial & warehouse fire safety clearances, Hassantuk registration, and inspections.',
                'deliverables': [
                    'Civil Defense Registration',
                    'Commercial / Industrial / Warehouse Safety Approvals',
                    'Fire Alarm & Suppression System Clearance',
                    'Fire Inspection Booking',
                    'Emergency Evacuation Plans',
                    'Hassantuk System Registration & Certificate',
                ],
            },
            {
                'slug': 'environment-waste-ead-tadweer',
                'title': 'Environment & Waste Approvals',
                'authority': 'EAD / Tadweer',
                'summary': 'Environmental impact permits and industrial Tadweer waste management compliance.',
                'deliverables': [
                    'EAD Environmental Permits',
                    'Industrial Environmental Clearance',
                    'Tadweer Waste Management Contracts & Permits',
                ],
            },
            {
                'slug': 'tdra-telecom-approvals',
                'title': 'TDRA Approvals',
                'authority': 'TDRA',
                'summary': 'Telecom equipment type approvals, dealer registration, and customs release permits.',
                'deliverables': [
                    'Telecom Device Type Approval',
                    'Dealer Registration',
                    'Commercial & Personal Customs Release Permits',
                    'SIM Point-of-Sale Registration',
                ],
            },
            {
                'slug': 'tourism-culture-municipality-approvals',
                'title': 'Tourism, Culture & Municipality Approvals',
                'authority': 'DCT / DMT / ADQCC',
                'summary': 'Hotel, holiday home & event permits, signage permits, and ADQCC quality conformity.',
                'deliverables': [
                    'DCT Hotel / Holiday Home / Event / Tourism Permits',
                    'DMT / Municipality Commercial Permits',
                    'Signage & Advertising Permits',
                    'ADQCC Quality & Conformity Certificates',
                ],
            },
            {
                'slug': 'healthcare-facility-approvals',
                'title': 'Healthcare Facility Approvals',
                'authority': 'DOH / DHA / MOHAP',
                'summary': 'Regulatory facility licensing for clinics, pharmacies, and medical centers across the UAE.',
                'deliverables': [
                    'Clinic Facility Licensing & Approvals',
                    'Medical Center Approvals',
                    'Pharmacy Licensing & Approvals',
                    'Healthcare Facility Inspection Coordination',
                ],
            },
        ],
    },
    {
        'sequence_number': 3,
        'slug': 'visa-immigration',
        'name': 'Visa, Immigration & Emirates ID Services',
        'short_tab_label': 'Visa & Emirates ID',
        'description': 'UAE Golden Visas, family sponsorship, domestic worker & employment visas, visit visas, SEHA medical, and Emirates ID typing.',
        'icon_name': 'id-card',
        'landmark_motif': 'burj-al-arab',
        'items': [
            {
                'slug': 'uae-golden-visa',
                'title': 'UAE Golden Visa',
                'authority': 'ICP / GDRFA',
                'summary': '10-year residency nomination and family sponsorship for investors, executives, doctors, engineers, and top graduates.',
                'deliverables': [
                    '10-Year Residency Nomination & Issuance',
                    'Real Estate & Public Investors Visa',
                    'Entrepreneurs & Skilled Professionals Visa',
                    'Doctors, Engineers & Scientists Nomination',
                    'Outstanding Students & Graduates Visa',
                    'Humanitarian Pioneers Visa',
                    'Family Sponsorship under Golden Visa',
                ],
            },
            {
                'slug': 'family-residence-visa',
                'title': 'Family Residence Visa',
                'authority': 'ICP / GDRFA',
                'summary': 'Complete sponsorship, status change, medical booking, and renewal for spouses, children, newborns, and parents.',
                'deliverables': [
                    'Spouse Visa',
                    'Children & Newborn Baby Visa',
                    'Parents Sponsorship',
                    'Entry Permit & In-Country Status Change',
                    'Medical Fitness Booking',
                    'Visa Stamping, Renewal, Cancellation & Holding',
                ],
            },
            {
                'slug': 'domestic-worker-visa',
                'title': 'Domestic Worker Visa',
                'authority': 'ICP / Tadbeer',
                'summary': 'Sponsorship, transfers, renewals, and deposit applications for housemaids, nannies, drivers, cooks, and caregivers.',
                'deliverables': [
                    'Housemaid, Nanny, Driver, Cook & Caregiver Visa',
                    'New Application, Renewal & Transfer',
                    'Cancellation & Exit Processing',
                    'Deposit Maid Visa & Tadbeer Sponsorship',
                ],
            },
            {
                'slug': 'employment-partner-green-visas',
                'title': 'Employment, Partner & Green Visas',
                'authority': 'ICP / MOHRE',
                'summary': 'Work permits, Green Visas, investor/partner visas, freelance visas, quota changes, and absconding clearance.',
                'deliverables': [
                    'Work Permit & Job Offer Letter',
                    'Employment Entry Permit & Status Change',
                    'Green Visa & Partner / Investor Visa',
                    'Freelance Visa, Renewal & Cancellation',
                    'Absconding Report / Removal & Person Code Merging',
                    'Quota Modification & File Opening',
                ],
            },
            {
                'slug': 'visit-tourist-visas',
                'title': 'Visit & Tourist Visas',
                'authority': 'ICP / GDRFA',
                'summary': 'Short-term and multiple-entry UAE tourist visas, extensions, and visit-to-residence conversions.',
                'deliverables': [
                    '30-Day & 60-Day Visit Visa',
                    'Multiple-Entry Tourist Visa',
                    'Visa Extension',
                    'Visit-to-Residence Visa Conversion',
                    'GCC Resident Entry Permit',
                ],
            },
            {
                'slug': 'emirates-id-services',
                'title': 'Emirates ID Services',
                'authority': 'ICP (Federal Authority)',
                'summary': 'Authorized Emirates ID typing, biometric appointments, replacements, and demographic updates across all Emirates.',
                'deliverables': [
                    'Authorized Emirates ID Typing',
                    'New Application & Renewal',
                    'Lost / Damaged Card Replacement',
                    'Data Update (Name, Mobile, Nationality, Passport)',
                    'Profession Change & Biometric Appointment Booking',
                ],
            },
            {
                'slug': 'medical-health-screening',
                'title': 'Medical & Health Screening',
                'authority': 'SEHA / Preventive Medicine',
                'summary': 'Visa medical fitness test scheduling, urgent VIP bookings, and occupational health card renewals.',
                'deliverables': [
                    'SEHA & Screening Center Medical Test Registration',
                    'Urgent / VIP Medical Booking',
                    'Occupational Health Card Registration & Renewal',
                ],
            },
        ],
    },
    {
        'sequence_number': 4,
        'slug': 'labour-tasheel',
        'name': 'Labour, Tasheel, Tawjeeh & Tadbeer Services',
        'short_tab_label': 'MOHRE & Tasheel',
        'description': 'MOHRE-authorized Tasheel work permits, Tawjeeh employer/worker orientation, and Tadbeer domestic worker documentation.',
        'icon_name': 'briefcase-business',
        'landmark_motif': 'dubai-frame',
        'items': [
            {
                'slug': 'authorized-tasheel-services',
                'title': 'Authorized Tasheel Services',
                'authority': 'MOHRE',
                'summary': 'Official MOHRE work permit typing, job offers, labour contracts, electronic signature cards, and WPS updates.',
                'deliverables': [
                    'MOHRE Work Permits & Quota Requests',
                    'Offer Letters & Labour Contract Typing / Modification',
                    'Electronic Signature Card',
                    'Labour Card Issuance / Renewal / Cancellation',
                    'Salary & WPS Complaints & Establishment Updates',
                    'Part-Time / Temporary Work Permits',
                ],
            },
            {
                'slug': 'authorized-tawjeeh-services',
                'title': 'Authorized Tawjeeh Services',
                'authority': 'MOHRE',
                'summary': 'Mandatory MOHRE employee and employer orientation sessions, labour law awareness, and contract verification.',
                'deliverables': [
                    'Mandatory Worker & Employer Orientation Classes',
                    'UAE Labour Law Awareness Training',
                    'Labour Contract Signing & Verification',
                ],
            },
            {
                'slug': 'tadbeer-services',
                'title': 'Tadbeer Services',
                'authority': 'MOHRE Tadbeer',
                'summary': 'Domestic worker recruitment contracts, transfers, renewals, cancellations, and compliance filings.',
                'deliverables': [
                    'Domestic Worker Recruitment Documentation',
                    'Sponsorship Contracts & Transfers',
                    'Renewals, Cancellations & Absconding Reports',
                ],
            },
        ],
    },
    {
        'sequence_number': 5,
        'slug': 'tax-accounting',
        'name': 'Tax, Accounting & Financial Services',
        'short_tab_label': 'Tax & FTA Accounting',
        'description': '9% UAE Corporate Tax registration & filing, VAT & Excise compliance, Tax Residency Certificates, and FTA advisory.',
        'icon_name': 'percent',
        'landmark_motif': 'grand-mosque',
        'items': [
            {
                'slug': 'corporate-tax-services',
                'title': 'Corporate Tax Services',
                'authority': 'FTA (Federal Tax Authority)',
                'summary': 'End-to-end 9% UAE Corporate Tax registration, return filings, Small Business Relief, and deregistration.',
                'deliverables': [
                    '9% UAE Corporate Tax Registration',
                    'Corporate Tax Return Filing',
                    'FTA Compliance & Small Business Relief Support',
                    'Corporate Tax Deregistration',
                ],
            },
            {
                'slug': 'vat-excise-tax-services',
                'title': 'VAT & Excise Tax Services',
                'authority': 'FTA (Federal Tax Authority)',
                'summary': 'Monthly and quarterly VAT returns, VAT amendments, Excise Tax registration, and Tax Residency Certificates.',
                'deliverables': [
                    'VAT Registration & Amendment',
                    'Monthly / Quarterly VAT Return Filing',
                    'VAT Deregistration',
                    'Excise Tax Registration',
                    'Tax Residency Certificate (TRC)',
                ],
            },
            {
                'slug': 'tax-advisory-compliance',
                'title': 'Tax Advisory & Compliance',
                'authority': 'FTA (Federal Tax Authority)',
                'summary': 'Tax penalty reviews, FTA clarification submissions, and reconsideration petitions.',
                'deliverables': [
                    'UAE Tax Consulting',
                    'FTA Penalty Review',
                    'Clarification & Reconsideration Requests',
                ],
            },
        ],
    },
    {
        'sequence_number': 6,
        'slug': 'education-attestation',
        'name': 'Education, Attestation, Equivalency & Translation Services',
        'short_tab_label': 'Attestation & Translation',
        'description': 'MOFA & Embassy attestation, MOE degree equivalency, DataFlow verification, and MOJ-certified legal translation in 30+ languages.',
        'icon_name': 'graduation-cap',
        'landmark_motif': 'museum-future',
        'items': [
            {
                'slug': 'adek-moe-education-services',
                'title': 'ADEK / ADEC & MOE Education Services',
                'authority': 'ADEK / Ministry of Education',
                'summary': 'School report card attestation, transfer certificates, and student registration support.',
                'deliverables': [
                    'Attested School Report Cards & Transfer Certificates',
                    'Student Registration Support',
                    'Private School Document Attestation',
                    'MOE Certificate Attestation',
                ],
            },
            {
                'slug': 'educational-certificate-attestation',
                'title': 'Educational Certificate Attestation',
                'authority': 'HRD / Embassy / MOFA',
                'summary': 'Complete attestation for degrees, diplomas, mark sheets, and academic transcripts.',
                'deliverables': [
                    'Degree & Diploma Attestation',
                    'Mark Sheets, Transcripts & School Certificates',
                    'Home Country HRD / Notary, UAE Embassy & MOFA Attestation',
                ],
            },
            {
                'slug': 'personal-civil-document-attestation',
                'title': 'Personal & Civil Document Attestation',
                'authority': 'MOFA / Embassies',
                'summary': 'Marriage, birth, death, divorce, medical, single-status, and police clearance certificate attestation.',
                'deliverables': [
                    'Marriage & Birth Certificate Attestation',
                    'Death, Divorce & Single Status Certificates',
                    'Medical & Police Clearance Attestation',
                    'MOFA & Embassy Legalization',
                ],
            },
            {
                'slug': 'commercial-document-attestation',
                'title': 'Commercial Document Attestation',
                'authority': 'Chamber of Commerce / MOFA',
                'summary': 'Legalization of Power of Attorney, Board Resolutions, MOA, commercial invoices, and certificates of origin.',
                'deliverables': [
                    'Power of Attorney & Board Resolution Attestation',
                    'MOA & Agency Agreements Attestation',
                    'Commercial Invoices & Certificate of Origin',
                    'Chamber of Commerce & MOFA Attestation',
                ],
            },
            {
                'slug': 'equivalency-verification-services',
                'title': 'Equivalency & Verification Services',
                'authority': 'MOE / DataFlow / QuadraBay',
                'summary': 'UAE Ministry of Education degree equivalency alongside DataFlow and QuadraBay verification.',
                'deliverables': [
                    'UAE MOE Degree Equivalency',
                    'DataFlow Primary Source Verification',
                    'QuadraBay / Academic Verification Support',
                ],
            },
            {
                'slug': 'legal-certified-translation',
                'title': 'Translation Services',
                'authority': 'Ministry of Justice (MOJ)',
                'summary': 'MOJ-certified legal, technical, medical, and academic translations across Arabic, English, and 30+ languages.',
                'deliverables': [
                    'MOJ-Certified Legal Translation',
                    'Normal, Technical, Medical & Academic Translation',
                    'Arabic, English & 30+ Supported Languages',
                ],
            },
        ],
    },
    {
        'sequence_number': 7,
        'slug': 'family-judicial-legal',
        'name': 'Family, Judicial, Notary & Legal Services',
        'short_tab_label': 'Judicial & Legal',
        'description': 'Abu Dhabi civil marriage, ADJD & DIFC Wills registration, Power of Attorney drafting, and judicial notary typing.',
        'icon_name': 'scale',
        'landmark_motif': 'burj-khalifa',
        'items': [
            {
                'slug': 'marriage-services-uae',
                'title': 'Marriage Services',
                'authority': 'ADJD / Judicial Department',
                'summary': 'Abu Dhabi Civil Marriage registration, Sharia marriage typing, pre-marital screening, and legalization.',
                'deliverables': [
                    'Abu Dhabi Civil Marriage Application & Registration',
                    'Sharia-Compliant Marriage Documentation',
                    'Pre-Marital Screening Coordination',
                    'Marriage Certificate Legalization',
                ],
            },
            {
                'slug': 'wills-inheritance-services',
                'title': 'Wills & Inheritance Services',
                'authority': 'ADJD / DIFC Courts',
                'summary': 'Non-Muslim & expat wills for property, assets, and guardianship alongside succession certificates.',
                'deliverables': [
                    'ADJD & DIFC Will Registration',
                    'Personal, Property, Financial & Guardianship Wills',
                    'Heirship / Succession Certificate Applications',
                ],
            },
            {
                'slug': 'judicial-notary-typing',
                'title': 'Judicial & Notary Typing Services',
                'authority': 'ADJD / MOJ Public Notary',
                'summary': 'Power of Attorney, legal notices, affidavits, share sale agreements, and litigation court typing.',
                'deliverables': [
                    'ADJD Judicial Typing',
                    'General & Special Power of Attorney Drafting',
                    'Affidavits, Declarations & Legal Notices',
                    'Contracts, Share Sale Agreements & Litigation Typing',
                ],
            },
        ],
    },
    {
        'sequence_number': 8,
        'slug': 'birth-death-repatriation',
        'name': 'Birth, Death, Embalming & Repatriation Services',
        'short_tab_label': 'Vital & Repatriation',
        'description': 'Bilingual newborn birth certificates & visa packages, death certification, and compassionate DOH/TAMM repatriation clearance.',
        'icon_name': 'file-heart',
        'landmark_motif': 'arch-gateway',
        'items': [
            {
                'slug': 'birth-certificate-services',
                'title': 'Birth Certificate Services',
                'authority': 'DOH / TAMM / MOFA',
                'summary': 'Newborn birth notification, Arabic/English certificate issuance, replacements, and newborn visa packages.',
                'deliverables': [
                    'Newborn Birth Notification',
                    'Official Birth Certificate Issuance (Arabic & English)',
                    'Lost / Damaged Birth Certificate & Name Correction',
                    'Newborn Passport, Residence Visa & Emirates ID Package',
                    'MOFA & Embassy Attestation',
                ],
            },
            {
                'slug': 'death-certificate-services',
                'title': 'Death Certificate Services',
                'authority': 'DOH / TAMM',
                'summary': 'Compassionate handling of death notification, bilingual death certificates, burial permits, and attestation.',
                'deliverables': [
                    'Death Notification',
                    'Official Death Certificate (Arabic & English)',
                    'Cause of Death Report & Burial Permit Processing',
                    'MOFA & Embassy Attestation',
                ],
            },
            {
                'slug': 'embalming-repatriation-deceased',
                'title': 'Embalming & Repatriation of the Deceased',
                'authority': 'DOH / TAMM / Police / Embassy',
                'summary': 'End-to-end TAMM embalming permits, police NOCs, embassy clearance, visa cancellation, and air cargo coordination.',
                'deliverables': [
                    'DOH Embalming & Deporting the Deceased via TAMM',
                    'Police No Objection Certificate (NOC)',
                    'Embassy Clearance & Passport Cancellation',
                    'Visa & Emirates ID Cancellation for Deceased',
                    'Air Cargo & Repatriation Documentation Support',
                ],
            },
        ],
    },
    {
        'sequence_number': 9,
        'slug': 'traffic-driving-transport',
        'name': 'Traffic, Driving & Transport Services',
        'short_tab_label': 'Traffic & Transport',
        'description': 'Traffic file opening, driving license conversion & renewal, Mulkiya registration, ITC permits, Darb, Salik, and Mawaqif.',
        'icon_name': 'car',
        'landmark_motif': 'burj-al-arab',
        'items': [
            {
                'slug': 'driving-license-services',
                'title': 'Driving License Services',
                'authority': 'Abu Dhabi Police / TAMM',
                'summary': 'Traffic file opening, foreign license translation & conversion, renewals, and international permits.',
                'deliverables': [
                    'Traffic File Opening & Driving License Renewal',
                    'Foreign Driving License Translation & Conversion',
                    'Eye Test Coordination & Lost License Replacement',
                    'International Driving Permit',
                ],
            },
            {
                'slug': 'vehicle-registration-mulkiya',
                'title': 'Vehicle & Registration Services',
                'authority': 'Abu Dhabi Police / TAMM',
                'summary': 'Mulkiya new registration & renewal, ownership transfers, vehicle export certificates, and plate reservations.',
                'deliverables': [
                    'Vehicle Registration / Mulkiya New & Renewal',
                    'Vehicle Ownership Transfer',
                    'Vehicle Export & Transfer Certificates',
                    'Number Plate Reservation & Insurance Linking',
                ],
            },
            {
                'slug': 'transport-tolls-permits',
                'title': 'Transport & Tolls',
                'authority': 'ITC / Darb / Salik / Mawaqif',
                'summary': 'ITC commercial transport permits, Darb & Salik toll top-ups, and Mawaqif resident parking permits.',
                'deliverables': [
                    'ITC Commercial Transport Permits',
                    'Darb & Salik Toll Registration / Top-Up',
                    'Mawaqif Parking Permits',
                ],
            },
        ],
    },
    {
        'sequence_number': 10,
        'slug': 'police-moi-security',
        'name': 'Police, MOI & Security Services',
        'short_tab_label': 'Police & Security',
        'description': 'Police Clearance Certificates (PCC), lost item reports, CICPA & port security passes, and UAE Pass registration.',
        'icon_name': 'shield-check',
        'landmark_motif': 'dubai-frame',
        'items': [
            {
                'slug': 'police-clearance-certificates',
                'title': 'Police Certificates',
                'authority': 'MOI / Abu Dhabi Police',
                'summary': 'Official Good Conduct / Police Clearance Certificates and lost passport, EID, license, or plate reports.',
                'deliverables': [
                    'Police Clearance Certificate (Good Conduct Certificate)',
                    'Lost Passport, Emirates ID, License & Plate Certificates',
                ],
            },
            {
                'slug': 'security-passes-digital-identity',
                'title': 'Security Passes & Digital Identity',
                'authority': 'CICPA / MOI / UAE Pass',
                'summary': 'CICPA critical infrastructure & port passes alongside UAE Pass & MOI digital account support.',
                'deliverables': [
                    'CICPA Pass Registration & Renewal',
                    'Port Pass & Critical Infrastructure Permits',
                    'UAE Pass Registration & Troubleshooting Support',
                    'MOI Portal Applications',
                ],
            },
        ],
    },
    {
        'sequence_number': 11,
        'slug': 'fine-penalty-waivers',
        'name': 'Fine, Penalty & Waiver Services',
        'short_tab_label': 'Fines & Waivers',
        'description': 'Settlement and waiver/reduction petitions across traffic, immigration overstay, MOHRE labour, DED, FTA tax, and ILOE penalties.',
        'icon_name': 'receipt',
        'landmark_motif': 'grand-mosque',
        'items': [
            {
                'slug': 'traffic-police-fines',
                'title': 'Traffic & Police Fines',
                'authority': 'Abu Dhabi Police / MOI / ITC',
                'summary': 'Speeding, parking, Salik/Darb fine inquiries, settlements, and black points assistance.',
                'deliverables': [
                    'Speeding, Parking & Signal Violations',
                    'Salik / Darb Fines',
                    'Black Points Inquiry & Payment',
                ],
            },
            {
                'slug': 'immigration-residency-fines',
                'title': 'Immigration & Residency Fines',
                'authority': 'ICP / GDRFA',
                'summary': 'Visa overstay, late renewal, Emirates ID delay fines, and outpass leave permits.',
                'deliverables': [
                    'Visa Overstay Fines',
                    'Late Visa Renewal & Emirates ID Delay Fines',
                    'Outpass / Leave Permit Processing',
                ],
            },
            {
                'slug': 'business-labour-tax-iloe-fines',
                'title': 'Business, Labour, Tax & ILOE Fines',
                'authority': 'MOHRE / DED / FTA / ILOE',
                'summary': 'Clearing MOHRE contract fines, DED trade license violations, health insurance, FTA tax, and ILOE penalties.',
                'deliverables': [
                    'MOHRE / Labour Violations & Late Contract Fines',
                    'Trade License / DED & Health Insurance Delay Fines',
                    'FTA Tax Penalties',
                    'ILOE Non-Subscription Fine Payment & Removal',
                ],
            },
            {
                'slug': 'fine-waivers-reductions',
                'title': 'Waivers & Reductions',
                'authority': 'ICP / MOHRE / FTA',
                'summary': 'Preparing and submitting formal fine reduction, overstay waiver, and tax penalty waiver petitions.',
                'deliverables': [
                    'Fine Reduction Requests',
                    'Overstay Fine Waiver Applications',
                    'Tax Penalty Waiver Requests',
                ],
            },
        ],
    },
    {
        'sequence_number': 12,
        'slug': 'insurance-services',
        'name': 'Insurance Services',
        'short_tab_label': 'Insurance Services',
        'description': 'Daman & family health insurance, Golden Visa plans, mandatory ILOE subscription, motor insurance, and business policies.',
        'icon_name': 'heart-pulse',
        'landmark_motif': 'museum-future',
        'items': [
            {
                'slug': 'daman-health-insurance',
                'title': 'Daman Health Insurance',
                'authority': 'Daman / DOH Abu Dhabi',
                'summary': 'Daman policy issuance, renewals, company endorsements, Certificates of Continuity, and fine settlements.',
                'deliverables': [
                    'New Policy & Policy Renewal',
                    'Company Endorsement & Member Addition / Deletion',
                    'Certificate of Continuity (CoC) & Fine Settlement',
                ],
            },
            {
                'slug': 'health-family-insurance',
                'title': 'Health & Family Insurance',
                'authority': 'DOH / DHA',
                'summary': 'Individual, corporate group, Golden Visa, family health & life, and Northern Emirates medical plans.',
                'deliverables': [
                    'Individual & Employee / Group Health Insurance',
                    'Golden Visa Health Insurance',
                    'Family Health, Life & Northern Emirates Plans',
                ],
            },
            {
                'slug': 'vehicle-motor-insurance',
                'title': 'Vehicle / Motor Insurance',
                'authority': 'UAE Insurers',
                'summary': 'Third-party liability and comprehensive motor coverage with multi-insurer quote comparisons.',
                'deliverables': [
                    'Third-Party Liability Insurance',
                    'Comprehensive Motor Insurance',
                    'Policy Comparison & Renewal',
                ],
            },
            {
                'slug': 'iloe-travel-property-insurance',
                'title': 'ILOE & Other Insurance',
                'authority': 'ILOE / Commercial Insurers',
                'summary': 'Mandatory UAE Involuntary Loss of Employment coverage plus travel, property, and commercial insurance.',
                'deliverables': [
                    'Mandatory ILOE Subscription & Renewal',
                    'Travel Insurance',
                    'Property / Business Insurance',
                ],
            },
        ],
    },
    {
        'sequence_number': 13,
        'slug': 'housing-property-utilities',
        'name': 'Housing, Property, Municipality & Utility Services',
        'short_tab_label': 'Tawtheeq & Utilities',
        'description': 'Tawtheeq tenancy contract registration, ADREC property services, TAQA/ADDC utility transfers, and TAMM portal transactions.',
        'icon_name': 'home',
        'landmark_motif': 'burj-khalifa',
        'items': [
            {
                'slug': 'tenancy-real-estate-tawtheeq',
                'title': 'Tenancy & Real Estate Services',
                'authority': 'DMT / ADREC / Rental Dispute',
                'summary': 'Tawtheeq tenancy registration, modifications & cancellations, property valuation, and rental dispute filings.',
                'deliverables': [
                    'Tawtheeq Tenancy Contract Registration, Renewal & Cancellation',
                    'ADREC / Municipality Property Registration',
                    'Title Deed Services & Property Valuation Support',
                    'Rental Dispute Filing',
                ],
            },
            {
                'slug': 'utility-municipal-taqa-tamm',
                'title': 'Utility & Municipal Services',
                'authority': 'TAQA / ADDC / Tadweer / TAMM',
                'summary': 'Water and electricity move-in/move-out accounts, Tadweer waste setup, Mawaqif permits, and TAMM filing.',
                'deliverables': [
                    'TAQA / ADDC Water & Electricity Move-In, Move-Out & Transfer',
                    'TAQA Water Solutions & Tadweer Waste Account Setup',
                    'Mawaqif Resident Parking Permits',
                    'TAMM Portal Individual & Business Services',
                ],
            },
        ],
    },
    {
        'sequence_number': 14,
        'slug': 'professional-healthcare-licensing',
        'name': 'Professional, Healthcare, Engineering & Media Licensing',
        'short_tab_label': 'Pro Licensing',
        'description': 'DOH, DHA & MOHAP healthcare licensing, DMT engineering registration, and UAE Media Council influencer/advertiser permits.',
        'icon_name': 'stethoscope',
        'landmark_motif': 'arch-gateway',
        'items': [
            {
                'slug': 'healthcare-professional-licensing',
                'title': 'Healthcare Professional Licensing',
                'authority': 'DOH / DHA / MOHAP / DataFlow',
                'summary': 'End-to-end licensing, DataFlow verification, exam booking & transfers for doctors, dentists, nurses, and pharmacists.',
                'deliverables': [
                    'DOH (Abu Dhabi), DHA (Dubai) & MOHAP Licensing',
                    'DataFlow Verification & Exam Booking',
                    'License Activation, Renewal & Transfer',
                    'Coverage for GPs, Specialists, Consultants, Dentists, Nurses, Pharmacists & Allied Health',
                ],
            },
            {
                'slug': 'engineering-licensing-uae',
                'title': 'Engineering Licensing',
                'authority': 'DMT / Dubai Municipality / Society of Engineers',
                'summary': 'New engineering registration, classification upgrades, and annual license renewals.',
                'deliverables': [
                    'UAE / Abu Dhabi DMT / Dubai Municipality Registration',
                    'Society of Engineers Registration',
                    'New Engineering License, Renewal & Classification',
                ],
            },
            {
                'slug': 'media-advertising-licensing',
                'title': 'Media & Advertising Licensing',
                'authority': 'UAE Media Council',
                'summary': 'Advertiser permits, social media influencer licenses, and commercial media trade licensing.',
                'deliverables': [
                    'UAE Media Council Advertiser Permit',
                    'Influencer License & Social Media Freelance Permit',
                    'Commercial Media Trade License',
                ],
            },
        ],
    },
    {
        'sequence_number': 15,
        'slug': 'embassy-consulate-norka-travel',
        'name': 'Embassy, Consulate, NORKA & Travel Services',
        'short_tab_label': 'Embassy & NORKA',
        'description': 'Indian & foreign passport renewals, BLS/VFS consular forms, NORKA Roots & Pravasi cards, air ticketing, and travel packages.',
        'icon_name': 'globe',
        'landmark_motif': 'burj-al-arab',
        'items': [
            {
                'slug': 'embassy-consulate-services',
                'title': 'Embassy & Consulate Services',
                'authority': 'BLS / VFS / Indian & Foreign Embassies',
                'summary': 'Passport renewal typing, consular forms, emergency certificates, Embassy PCC, and birth/death registration.',
                'deliverables': [
                    'Indian & Foreign Passport Renewal Support',
                    'BLS / VFS / Consular Form Typing',
                    'Emergency Certificates, Embassy PCC & Affidavits',
                    'Newborn Birth & Death Registration at Embassy',
                ],
            },
            {
                'slug': 'norka-roots-services',
                'title': 'NORKA Services',
                'authority': 'NORKA Roots Kerala',
                'summary': 'NORKA Roots registration, ID card applications, and Pravasi insurance coverage for Kerala expatriates.',
                'deliverables': [
                    'NORKA Roots Registration',
                    'NORKA ID Card Application & Renewal',
                    'Pravasi Insurance Coverage for Kerala Expatriates',
                ],
            },
            {
                'slug': 'travel-tourism-services',
                'title': 'Travel & Tourism Services',
                'authority': 'International Travel Desk',
                'summary': 'Air ticketing, UAE and international visit visas, custom holidays, and Umrah travel packages.',
                'deliverables': [
                    'Air Ticketing',
                    'UAE & International Visit Visas',
                    'Holiday Packages & Umrah Visa / Packages',
                ],
            },
        ],
    },
    {
        'sequence_number': 16,
        'slug': 'digital-marketing-web',
        'name': 'Digital Marketing, Branding & Web Services',
        'short_tab_label': 'Digital & Branding',
        'description': 'Corporate branding & print design, custom web & e-commerce builds, UAE Local SEO, paid performance ads, and WhatsApp CRM.',
        'icon_name': 'megaphone',
        'landmark_motif': 'museum-future',
        'items': [
            {
                'slug': 'social-media-marketing-management',
                'title': 'Social Media Marketing & Management',
                'authority': 'Takhlees Digital Studio',
                'summary': 'Full social calendar execution, short-form reels production, community management, and influencer campaigns.',
                'deliverables': [
                    'Social Media Management & Content Calendars',
                    'Short-Form Reels Production',
                    'Community Management & Influencer Campaigns',
                ],
            },
            {
                'slug': 'seo-local-gbp-optimization',
                'title': 'Search Engine Optimization & Local SEO',
                'authority': 'Takhlees Digital Studio',
                'summary': 'On-page, off-page, technical & Local SEO plus Google Business Profile optimization and audits.',
                'deliverables': [
                    'On-Page, Off-Page, Technical & Local SEO',
                    'Google Business Profile Setup & Review Management',
                    'Keyword Research & Website SEO Audits',
                ],
            },
            {
                'slug': 'paid-advertising-performance',
                'title': 'Paid Advertising & Performance Marketing',
                'authority': 'Google / Meta / TikTok / LinkedIn',
                'summary': 'High-intent Search, YouTube, Meta, TikTok, Snapchat, and LinkedIn lead generation & retargeting.',
                'deliverables': [
                    'Google Search, Display & YouTube Ads',
                    'Meta (Facebook & Instagram), TikTok, Snapchat & LinkedIn Ads',
                    'Lead Generation Campaigns & Conversion Tracking',
                ],
            },
            {
                'slug': 'branding-graphic-design-print',
                'title': 'Branding, Graphic Design & Print Collateral',
                'authority': 'Takhlees Digital Studio',
                'summary': 'Logos, brand guidelines, company profiles, brochures, business cards, roll-up banners, signage, and corporate stamps.',
                'deliverables': [
                    'Logo Design & Brand Identity Guidelines',
                    'Company Profiles, Brochures, Flyers & Business Cards',
                    'Roll-Up Banners, Signage & Corporate Stamps / Printing',
                ],
            },
            {
                'slug': 'website-design-ecommerce-dev',
                'title': 'Website Design, Development & E-Commerce',
                'authority': 'Web & Cloud Engineering',
                'summary': 'Corporate websites, landing pages, Shopify/WordPress/custom e-commerce stores, hosting, and speed tuning.',
                'deliverables': [
                    'Corporate Websites & High-Converting Landing Pages',
                    'WordPress / Shopify / Custom Web & E-Commerce Stores',
                    'UI/UX Design, Domain, Hosting & Speed Maintenance',
                ],
            },
            {
                'slug': 'content-creation-video-photography',
                'title': 'Content Creation, Video & Photography',
                'authority': 'Takhlees Creative Production',
                'summary': 'Commercial shoots, corporate videos, motion graphics, and bilingual Arabic/English SEO copywriting.',
                'deliverables': [
                    'Commercial & Product Photography',
                    'Corporate Videos, Promotional Reels & Motion Graphics',
                    'Arabic & English Copywriting & SEO Blog Writing',
                ],
            },
            {
                'slug': 'direct-marketing-automation-analytics',
                'title': 'Direct Marketing, Automation & Analytics',
                'authority': 'CRM & Analytics Desk',
                'summary': 'WhatsApp Business API marketing, email newsletters, SMS campaigns, CRM lead automation, and monthly reporting.',
                'deliverables': [
                    'WhatsApp Business API & Broadcast Marketing',
                    'Email Newsletters & SMS Campaigns',
                    'CRM Lead Automation & Monthly Analytics Reports',
                ],
            },
        ],
    },
]


class Command(BaseCommand):
    help = 'Idempotently seed all 16 Takhlees UAE service categories and their real client services.'

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        cat_created = 0
        cat_updated = 0
        item_created = 0
        item_updated = 0

        for cat_data in CATEGORIES_CATALOG:
            items = cat_data['items']
            keywords = ', '.join(
                [item['title'] for item in items]
                + [item['authority'] for item in items if item.get('authority')]
                + [
                    deliverable
                    for item in items
                    for deliverable in item.get('deliverables', [])
                ]
            )

            category_obj, created = ServiceCategory.objects.update_or_create(
                slug=cat_data['slug'],
                defaults={
                    'sequence_number': cat_data['sequence_number'],
                    'name': cat_data['name'],
                    'short_tab_label': cat_data['short_tab_label'],
                    'description': cat_data['description'],
                    'icon_name': cat_data['icon_name'],
                    'landmark_motif': cat_data['landmark_motif'],
                    'search_keywords': keywords,
                    'is_active': True,
                },
            )
            if created:
                cat_created += 1
            else:
                cat_updated += 1

            for idx, item_data in enumerate(items, start=1):
                _, i_created = ServiceItem.objects.update_or_create(
                    slug=item_data['slug'],
                    defaults={
                        'category': category_obj,
                        'sequence_number': idx,
                        'title': item_data['title'],
                        'authority': item_data['authority'],
                        'summary': item_data['summary'],
                        'deliverables': item_data['deliverables'],
                        'is_published': True,
                    },
                )
                if i_created:
                    item_created += 1
                else:
                    item_updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Services seed complete: Categories ({cat_created} created, {cat_updated} updated), '
                f'Service Items ({item_created} created, {item_updated} updated).'
            )
        )
