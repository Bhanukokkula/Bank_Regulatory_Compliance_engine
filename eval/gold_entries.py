"""Hand-labeled gold obligations for the frozen CFR slice.

Annotated by the same agent that designed the extraction prompt (see
eval/ANNOTATION_GUIDELINES.md) - not a blind, independent annotation. See
README Limitations. Entries must be listed in document order within each
section; duplicate verbatim_text strings resolve to sequential occurrences
in build_gold.py.
"""

GOLD_ENTRIES = []

# ---------------------------------------------------------------------------
# 31 CFR 1020.210 - AML program requirements for banks
# ---------------------------------------------------------------------------
GOLD_ENTRIES += [
    dict(
        section="1020.210",
        verbatim_text=(
            "A bank regulated by a Federal functional regulator shall be deemed to "
            "satisfy the requirements of 31 U.S.C. 5318(h)(1) if it implements and "
            "maintains an anti-money laundering program that:"
        ),
        actor="the bank",
        modality="conditional",
        trigger="bank is regulated by a Federal functional regulator",
        action="implement and maintain an anti-money laundering program",
        obligation_type="program",
        normalized_statement="A federally-regulated bank must implement and maintain an AML program.",
    ),
    dict(
        section="1020.210",
        verbatim_text="Complies with the requirements of §§ 1010.610 and 1010.620 of this chapter;",
        actor="the bank",
        modality="mandatory",
        action="comply with the requirements of 31 CFR 1010.610 and 1010.620",
        obligation_type="program",
        normalized_statement="The bank's AML program must comply with 31 CFR 1010.610 and 1010.620.",
    ),
    dict(
        section="1020.210",
        verbatim_text="A system of internal controls to assure ongoing compliance;",
        actor="the bank",
        modality="mandatory",
        action="include a system of internal controls to assure ongoing compliance",
        obligation_type="program",
        normalized_statement="The AML program must include a system of internal controls.",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Independent testing for compliance to be conducted by bank personnel "
            "or by an outside party;"
        ),
        actor="the bank",
        modality="mandatory",
        action="include independent testing for compliance",
        obligation_type="program",
        normalized_statement="The AML program must include independent testing for compliance.",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Designation of an individual or individuals responsible for coordinating "
            "and monitoring day-to-day compliance;"
        ),
        actor="the bank",
        modality="mandatory",
        action="designate an individual responsible for day-to-day AML compliance",
        obligation_type="program",
        normalized_statement="The AML program must designate a compliance officer.",
    ),
    dict(
        section="1020.210",
        verbatim_text="Training for appropriate personnel; and",
        actor="the bank",
        modality="mandatory",
        action="provide training for appropriate personnel",
        obligation_type="training",
        normalized_statement="The AML program must include training for appropriate personnel.",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Appropriate risk-based procedures for conducting ongoing customer due "
            "diligence, to include, but not be limited to:"
        ),
        actor="the bank",
        modality="mandatory",
        action="include risk-based procedures for ongoing customer due diligence",
        obligation_type="program",
        normalized_statement="The AML program must include risk-based ongoing CDD procedures.",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Understanding the nature and purpose of customer relationships for the "
            "purpose of developing a customer risk profile; and"
        ),
        actor="the bank",
        modality="mandatory",
        action="understand the nature and purpose of customer relationships",
        obligation_type="program",
        normalized_statement="CDD procedures must develop a customer risk profile.",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Conducting ongoing monitoring to identify and report suspicious "
            "transactions and, on a risk basis, to maintain and update customer "
            "information."
        ),
        actor="the bank",
        modality="mandatory",
        action="conduct ongoing monitoring to identify and report suspicious transactions",
        obligation_type="program",
        normalized_statement="CDD procedures must include ongoing monitoring.",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "customer information shall include information regarding the beneficial "
            "owners of legal entity customers (as defined in § 1010.230 of this chapter); and"
        ),
        actor="the bank",
        modality="mandatory",
        action="include beneficial ownership information in customer information",
        obligation_type="program",
        normalized_statement="Customer information must include beneficial ownership info (federally regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text="Complies with the regulation of its Federal functional regulator governing such programs.",
        actor="the bank",
        modality="mandatory",
        action="comply with its Federal functional regulator's program regulations",
        obligation_type="program",
        normalized_statement="The AML program must comply with the bank's Federal functional regulator's rules.",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "A bank lacking a Federal functional regulator shall be deemed to satisfy "
            "the requirements of 31 U.S.C. 5318(h)(1) if the bank establishes and "
            "maintains a written anti-money laundering program that:"
        ),
        actor="the bank",
        modality="conditional",
        trigger="bank lacks a Federal functional regulator",
        action="establish and maintain a written anti-money laundering program",
        obligation_type="program",
        normalized_statement="A bank without a Federal regulator must establish a written AML program.",
    ),
    dict(
        section="1020.210",
        verbatim_text="Complies with the requirements of §§ 1010.610 and 1010.620 of this chapter; and",
        actor="the bank",
        modality="mandatory",
        action="comply with the requirements of 31 CFR 1010.610 and 1010.620",
        obligation_type="program",
        normalized_statement="The AML program must comply with 31 CFR 1010.610 and 1010.620 (non-federally-regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "A system of internal controls to assure ongoing compliance with the Bank "
            "Secrecy Act and the regulations set forth in 31 CFR Chapter X;"
        ),
        actor="the bank",
        modality="mandatory",
        action="include a system of internal controls",
        obligation_type="program",
        normalized_statement="The AML program must include a system of internal controls (non-federally-regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Independent testing for compliance to be conducted by bank personnel "
            "or by an outside party;"
        ),
        actor="the bank",
        modality="mandatory",
        action="include independent testing for compliance",
        obligation_type="program",
        normalized_statement="The AML program must include independent testing for compliance (non-federally-regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Designation of an individual or individuals responsible for coordinating "
            "and monitoring day-to-day compliance;"
        ),
        actor="the bank",
        modality="mandatory",
        action="designate an individual responsible for day-to-day AML compliance",
        obligation_type="program",
        normalized_statement="The AML program must designate a compliance officer (non-federally-regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text="Training for appropriate personnel; and",
        actor="the bank",
        modality="mandatory",
        action="provide training for appropriate personnel",
        obligation_type="training",
        normalized_statement="The AML program must include training (non-federally-regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Appropriate risk-based procedures for conducting ongoing customer due "
            "diligence, to include, but not be limited to:"
        ),
        actor="the bank",
        modality="mandatory",
        action="include risk-based procedures for ongoing customer due diligence",
        obligation_type="program",
        normalized_statement="The AML program must include risk-based ongoing CDD procedures (non-federally-regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Understanding the nature and purpose of customer relationships for the "
            "purpose of developing a customer risk profile; and"
        ),
        actor="the bank",
        modality="mandatory",
        action="understand the nature and purpose of customer relationships",
        obligation_type="program",
        normalized_statement="CDD procedures must develop a customer risk profile (non-federally-regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Conducting ongoing monitoring to identify and report suspicious "
            "transactions and, on a risk basis, to maintain and update customer "
            "information."
        ),
        actor="the bank",
        modality="mandatory",
        action="conduct ongoing monitoring to identify and report suspicious transactions",
        obligation_type="program",
        normalized_statement="CDD procedures must include ongoing monitoring (non-federally-regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "customer information shall include information regarding the beneficial "
            "owners of legal entity customers (as defined in § 1010.230); and"
        ),
        actor="the bank",
        modality="mandatory",
        action="include beneficial ownership information in customer information",
        obligation_type="program",
        normalized_statement="Customer information must include beneficial ownership info (non-federally-regulated banks).",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "Is approved by the board of directors or, if the bank does not have a "
            "board of directors, an equivalent governing body within the bank."
        ),
        actor="the bank",
        modality="mandatory",
        action="have the AML program approved by the board of directors",
        obligation_type="program",
        normalized_statement="The AML program must be approved by the board of directors.",
    ),
    dict(
        section="1020.210",
        verbatim_text=(
            "The bank shall make a copy of its anti-money laundering program available "
            "to the Financial Crimes Enforcement Network or its designee upon request."
        ),
        actor="the bank",
        modality="mandatory",
        trigger="upon request by FinCEN or its designee",
        action="make a copy of its AML program available to FinCEN",
        obligation_type="other",
        normalized_statement="The bank must make its AML program available to FinCEN upon request.",
    ),
]

# ---------------------------------------------------------------------------
# 31 CFR 1020.220 - Customer Identification Program (CIP)
# ---------------------------------------------------------------------------
GOLD_ENTRIES += [
    dict(
        section="1020.220",
        verbatim_text=(
            "must implement a written Customer Identification Program (CIP) "
            "appropriate for the bank's size and type of business that, at a "
            "minimum, includes each of the requirements of paragraphs (a)(1) "
            "through (5) of this section"
        ),
        actor="the bank",
        modality="mandatory",
        action="implement a written Customer Identification Program",
        obligation_type="program",
        normalized_statement="The bank must implement a written CIP.",
    ),
    dict(
        section="1020.220",
        verbatim_text="The CIP must be a part of the anti-money laundering compliance program.",
        actor="the bank",
        modality="mandatory",
        action="make the CIP part of the AML compliance program",
        obligation_type="program",
        normalized_statement="The CIP must be part of the AML program.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The CIP must include risk-based procedures for verifying the identity "
            "of each customer to the extent reasonable and practicable."
        ),
        actor="the bank",
        modality="mandatory",
        action="include risk-based identity verification procedures",
        obligation_type="verification",
        normalized_statement="The CIP must include risk-based identity verification procedures.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The CIP must contain procedures for opening an account that specify "
            "the identifying information that will be obtained from each customer."
        ),
        actor="the bank",
        modality="mandatory",
        action="specify identifying information to be obtained when opening an account",
        obligation_type="verification",
        normalized_statement="CIP procedures must specify what identifying info to obtain at account opening.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "the bank must obtain, at a minimum, the following information from "
            "the customer prior to opening an account:"
        ),
        actor="the bank",
        modality="mandatory",
        deadline="prior to opening an account",
        action="obtain minimum identifying information from the customer",
        obligation_type="verification",
        normalized_statement="The bank must obtain minimum identifying info before opening an account.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "Instead of obtaining a taxpayer identification number from a customer "
            "prior to opening the account, the CIP may include procedures for "
            "opening an account for a customer that has applied for, but has not "
            "received, a taxpayer identification number."
        ),
        actor="the bank",
        modality="permitted",
        trigger="customer has applied for but not received a TIN",
        action="open an account pending TIN receipt under documented procedures",
        obligation_type="verification",
        normalized_statement="The bank may open accounts for customers with a pending TIN application.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "the CIP must include procedures to confirm that the application was "
            "filed before the customer opens the account and to obtain the "
            "taxpayer identification number within a reasonable period of time "
            "after the account is opened."
        ),
        actor="the bank",
        modality="mandatory",
        deadline="within a reasonable period of time after the account is opened",
        action="confirm TIN application filing and obtain the TIN",
        obligation_type="verification",
        normalized_statement="The bank must confirm TIN application timing and obtain the TIN within a reasonable time.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "a bank may obtain the identifying information about a customer "
            "required under paragraph (a)(2)(i)(A) by acquiring it from a "
            "third-party source prior to extending credit to the customer."
        ),
        actor="the bank",
        modality="permitted",
        trigger="customer opens a credit card account",
        action="obtain identifying information from a third-party source",
        obligation_type="verification",
        normalized_statement="For credit card accounts, the bank may obtain ID info from a third party.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The CIP must contain procedures for verifying the identity of the "
            "customer, using information obtained in accordance with paragraph "
            "(a)(2)(i) of this section, within a reasonable time after the "
            "account is opened."
        ),
        actor="the bank",
        modality="mandatory",
        deadline="within a reasonable time after the account is opened",
        action="verify the identity of the customer",
        obligation_type="verification",
        normalized_statement="The CIP must include procedures to verify customer identity within a reasonable time.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "For a bank relying on documents, the CIP must contain procedures "
            "that set forth the documents that the bank will use."
        ),
        actor="the bank",
        modality="conditional",
        trigger="bank relies on documents for verification",
        action="set forth which documents will be used for verification",
        obligation_type="verification",
        normalized_statement="If relying on documents, the CIP must specify which documents will be used.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "For a bank relying on non-documentary methods, the CIP must contain "
            "procedures that describe the non-documentary methods the bank will use."
        ),
        actor="the bank",
        modality="conditional",
        trigger="bank relies on non-documentary methods for verification",
        action="describe the non-documentary verification methods to be used",
        obligation_type="verification",
        normalized_statement="If relying on non-documentary methods, the CIP must describe those methods.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The bank's non-documentary procedures must address situations where "
            "an individual is unable to present an unexpired government-issued "
            "identification document that bears a photograph or similar "
            "safeguard; the bank is not familiar with the documents presented; "
            "the account is opened without obtaining documents; the customer "
            "opens the account without appearing in person at the bank; and "
            "where the bank is otherwise presented with circumstances that "
            "increase the risk that the bank will be unable to verify the true "
            "identity of a customer through documents."
        ),
        actor="the bank",
        modality="mandatory",
        action="address identity-verification failure scenarios in non-documentary procedures",
        obligation_type="verification",
        normalized_statement="Non-documentary procedures must address verification-failure scenarios.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The CIP must address situations where, based on the bank's risk "
            "assessment of a new account opened by a customer that is not an "
            "individual, the bank will obtain information about individuals "
            "with authority or control over such account, including signatories, "
            "in order to verify the customer's identity."
        ),
        actor="the bank",
        modality="conditional",
        trigger="risk-based assessment of a non-individual customer's account",
        action="obtain information about individuals with authority or control over the account",
        obligation_type="verification",
        normalized_statement="For higher-risk non-individual customers, the CIP must obtain info on controlling individuals.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The CIP must include procedures for responding to circumstances in "
            "which the bank cannot form a reasonable belief that it knows the "
            "true identity of a customer."
        ),
        actor="the bank",
        modality="mandatory",
        action="include procedures for failed identity verification",
        obligation_type="verification",
        normalized_statement="The CIP must include procedures for when identity cannot be verified.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The CIP must include procedures for making and maintaining a record "
            "of all information obtained under the procedures implementing "
            "paragraph (a) of this section."
        ),
        actor="the bank",
        modality="mandatory",
        action="make and maintain a record of CIP information obtained",
        obligation_type="recordkeeping",
        normalized_statement="The CIP must include recordkeeping procedures for information obtained.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The bank must retain the information in paragraph (a)(3)(i)(A) of "
            "this section for five years after the date the account is closed "
            "or, in the case of credit card accounts, five years after the "
            "account is closed or becomes dormant."
        ),
        actor="the bank",
        modality="mandatory",
        deadline="five years after account closed (or becomes dormant for credit cards)",
        action="retain identifying information records",
        obligation_type="recordkeeping",
        normalized_statement="The bank must retain identifying-info records for 5 years after account closure.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The bank must retain the information in paragraphs (a)(3)(i)(B), "
            "(C), and (D) of this section for five years after the record is made."
        ),
        actor="the bank",
        modality="mandatory",
        deadline="five years after the record is made",
        action="retain verification-method and discrepancy-resolution records",
        obligation_type="recordkeeping",
        normalized_statement="The bank must retain verification records for 5 years after the record is made.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The CIP must include procedures for determining whether the "
            "customer appears on any list of known or suspected terrorists or "
            "terrorist organizations issued by any Federal government agency "
            "and designated as such by Treasury in consultation with the "
            "Federal functional regulators."
        ),
        actor="the bank",
        modality="mandatory",
        action="determine whether the customer appears on a government terrorist list",
        obligation_type="verification",
        normalized_statement="The CIP must include government list-screening procedures.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The procedures must require the bank to make such a determination "
            "within a reasonable period of time after the account is opened, "
            "or earlier, if required by another Federal law or regulation or "
            "Federal directive issued in connection with the applicable list."
        ),
        actor="the bank",
        modality="mandatory",
        deadline="within a reasonable period of time after the account is opened (or earlier if required)",
        action="make the government list determination within the required timeframe",
        obligation_type="verification",
        normalized_statement="The government list-screening determination must occur within a reasonable time.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The procedures must also require the bank to follow all Federal "
            "directives issued in connection with such lists."
        ),
        actor="the bank",
        modality="mandatory",
        action="follow all Federal directives connected to government lists",
        obligation_type="verification",
        normalized_statement="The bank must follow Federal directives connected to terrorist lists.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The CIP must include procedures for providing bank customers with "
            "adequate notice that the bank is requesting information to verify "
            "their identities."
        ),
        actor="the bank",
        modality="mandatory",
        action="provide customers adequate notice of identity-verification information requests",
        obligation_type="program",
        normalized_statement="The CIP must include procedures for customer notice of ID verification.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The CIP may include procedures specifying when a bank will rely on "
            "the performance by another financial institution (including an "
            "affiliate) of any procedures of the bank's CIP, with respect to any "
            "customer of the bank that is opening, or has opened, an account or "
            "has established a similar formal banking or business relationship "
            "with the other financial institution to provide or engage in "
            "services, dealings, or other financial transactions, provided that:"
        ),
        actor="the bank",
        modality="permitted",
        trigger=(
            "reliance is reasonable, the other institution is regulated by a "
            "Federal functional regulator, and it certifies annual AML compliance"
        ),
        action="rely on another financial institution's CIP performance",
        obligation_type="program",
        normalized_statement="The bank may rely on another financial institution's CIP under specified conditions.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "The appropriate Federal functional regulator, with the concurrence "
            "of the Secretary, may, by order or regulation, exempt any bank or "
            "type of account from the requirements of this section."
        ),
        actor="the appropriate Federal functional regulator",
        modality="permitted",
        action="exempt a bank or account type from CIP requirements",
        obligation_type="other",
        normalized_statement="A Federal functional regulator may exempt banks/accounts from CIP requirements.",
    ),
    dict(
        section="1020.220",
        verbatim_text=(
            "Nothing in this section relieves a bank of its obligation to comply "
            "with any other provision in this chapter, including provisions "
            "concerning information that must be obtained, verified, or "
            "maintained in connection with any account or transaction."
        ),
        actor="the bank",
        modality="mandatory",
        action="continue to comply with all other applicable provisions",
        obligation_type="other",
        normalized_statement="CIP compliance does not relieve the bank of other regulatory obligations.",
    ),
]

# ---------------------------------------------------------------------------
# 31 CFR 1010.230 - Beneficial ownership requirements for legal entity customers
# ---------------------------------------------------------------------------
GOLD_ENTRIES += [
    dict(
        section="1010.230",
        verbatim_text=(
            "Covered financial institutions are required to establish and "
            "maintain written procedures that are reasonably designed to "
            "identify and verify beneficial owners of legal entity customers "
            "and to include such procedures in their anti-money laundering "
            "compliance program required under 31 U.S.C. 5318(h) and its "
            "implementing regulations."
        ),
        actor="covered financial institutions",
        modality="mandatory",
        action="establish and maintain written beneficial-ownership ID/verification procedures",
        obligation_type="program",
        normalized_statement="Covered institutions must maintain written beneficial-ownership procedures as part of their AML program.",
    ),
    dict(
        section="1010.230",
        verbatim_text=(
            "Identify the beneficial owner(s) of each legal entity customer at "
            "the time a new account is opened, unless the customer is otherwise "
            "excluded pursuant to paragraph (e) of this section or the account "
            "is exempted pursuant to paragraph (h) of this section."
        ),
        actor="covered financial institutions",
        modality="mandatory",
        trigger="a new account is opened for a legal entity customer",
        deadline="at account opening",
        action="identify the beneficial owner(s) of the legal entity customer",
        obligation_type="verification",
        normalized_statement="Beneficial owners must be identified at new account opening for legal entity customers.",
    ),
    dict(
        section="1010.230",
        verbatim_text=(
            "Verify the identity of each beneficial owner identified to the "
            "covered financial institution, according to risk-based procedures "
            "to the extent reasonable and practicable."
        ),
        actor="covered financial institutions",
        modality="mandatory",
        action="verify the identity of each identified beneficial owner",
        obligation_type="verification",
        normalized_statement="Beneficial owners' identities must be verified using risk-based procedures.",
    ),
    dict(
        section="1010.230",
        verbatim_text=(
            "A covered financial institution may rely on the information "
            "supplied by the legal entity customer regarding the identity of "
            "its beneficial owner or owners, provided that it has no knowledge "
            "of facts that would reasonably call into question the reliability "
            "of such information."
        ),
        actor="covered financial institutions",
        modality="permitted",
        trigger="no knowledge of facts calling reliability into question",
        action="rely on customer-supplied beneficial ownership information",
        obligation_type="verification",
        normalized_statement="The institution may rely on customer-supplied beneficial ownership info absent contrary knowledge.",
    ),
    dict(
        section="1010.230",
        verbatim_text=(
            "Covered financial institutions are exempt from the requirements to "
            "identify and verify the identity of the beneficial owner(s) set "
            "forth in paragraphs (a) and (b)(1) and (2) of this section only to "
            "the extent the financial institution opens an account for a legal "
            "entity customer that is:"
        ),
        actor="covered financial institutions",
        modality="conditional",
        trigger="account opened for specified low-risk legal entity customer categories",
        action="apply the beneficial-ownership exemption",
        obligation_type="other",
        normalized_statement="Certain low-risk accounts are exempt from beneficial ownership ID/verification.",
    ),
    dict(
        section="1010.230",
        verbatim_text=(
            "The exemptions identified in paragraphs (h)(1)(ii) through (iv) of "
            "this section do not apply to transaction accounts through which a "
            "legal entity customer can make payments to, or receive payments "
            "from, third parties."
        ),
        actor="covered financial institutions",
        modality="conditional",
        trigger="the account is a transaction account permitting third-party payments",
        action="not apply the beneficial-ownership exemption to such accounts",
        obligation_type="other",
        normalized_statement="The exemption does not apply to third-party-payment transaction accounts.",
    ),
    dict(
        section="1010.230",
        verbatim_text=(
            "If there is the possibility of a cash refund on the account "
            "activity identified in paragraphs (h)(1)(ii) through (iv) of this "
            "section, then beneficial ownership of the legal entity customer "
            "must be identified and verified by the financial institution as "
            "required by this section, either at the time of initial "
            "remittance, or at the time such refund occurs."
        ),
        actor="covered financial institutions",
        modality="conditional",
        trigger="possibility of a cash refund on an exempted account activity",
        action="identify and verify beneficial ownership",
        obligation_type="verification",
        normalized_statement="A possible cash refund triggers the beneficial-ownership requirement despite the exemption.",
    ),
    dict(
        section="1010.230",
        verbatim_text=(
            "A covered financial institution must establish procedures for "
            "making and maintaining a record of all information obtained under "
            "the procedures implementing paragraph (b) of this section."
        ),
        actor="covered financial institutions",
        modality="mandatory",
        action="establish procedures for making and maintaining beneficial-ownership records",
        obligation_type="recordkeeping",
        normalized_statement="The institution must maintain records of beneficial-ownership information obtained.",
    ),
    dict(
        section="1010.230",
        verbatim_text=(
            "A covered financial institution must retain the records made "
            "under paragraph (i)(1)(i) of this section for five years after "
            "the date the account is closed, and the records made under "
            "paragraph (i)(1)(ii) of this section for five years after the "
            "record is made."
        ),
        actor="covered financial institutions",
        modality="mandatory",
        deadline="five years after account closure or after the record is made",
        action="retain beneficial-ownership records for the specified period",
        obligation_type="recordkeeping",
        normalized_statement="Beneficial-ownership records must be retained for 5 years per the specified rule.",
    ),
    dict(
        section="1010.230",
        verbatim_text=(
            "A covered financial institution may rely on the performance by "
            "another financial institution (including an affiliate) of the "
            "requirements of this section with respect to any legal entity "
            "customer of the covered financial institution that is opening, "
            "or has opened, an account or has established a similar business "
            "relationship with the other financial institution to provide or "
            "engage in services, dealings, or other financial transactions, "
            "provided that:"
        ),
        actor="covered financial institutions",
        modality="permitted",
        trigger=(
            "reliance is reasonable, the other institution is regulated by a "
            "Federal functional regulator, and it certifies annual AML compliance"
        ),
        action="rely on another financial institution's beneficial-ownership performance",
        obligation_type="program",
        normalized_statement="The institution may rely on another institution's beneficial-ownership compliance under specified conditions.",
    ),
]

# ---------------------------------------------------------------------------
# 31 CFR 1010.311 - CTR filing obligation
# ---------------------------------------------------------------------------
GOLD_ENTRIES += [
    dict(
        section="1010.311",
        verbatim_text=(
            "Each financial institution other than a casino shall file a "
            "report of each deposit, withdrawal, exchange of currency or "
            "other payment or transfer, by, through, or to such financial "
            "institution which involves a transaction in currency of more "
            "than $10,000, except as otherwise provided in this section."
        ),
        actor="each financial institution other than a casino",
        modality="mandatory",
        trigger="a currency transaction of more than $10,000",
        action="file a currency transaction report",
        obligation_type="reporting",
        normalized_statement="Financial institutions must file a CTR for currency transactions over $10,000.",
    ),
    dict(
        section="1010.311",
        verbatim_text=(
            "In the case of the U.S. Postal Service, the obligation contained "
            "in the preceding sentence shall not apply to payments or "
            "transfers made solely in connection with the purchase of "
            "postage or philatelic products."
        ),
        actor="the U.S. Postal Service",
        modality="conditional",
        trigger="payment/transfer solely for postage or philatelic products",
        action="the CTR filing obligation does not apply",
        obligation_type="reporting",
        normalized_statement="USPS is exempt from CTR filing for postage/philatelic purchases.",
    ),
]

# ---------------------------------------------------------------------------
# 31 CFR 1020.320 - Suspicious Activity Reports (SAR)
# ---------------------------------------------------------------------------
GOLD_ENTRIES += [
    dict(
        section="1020.320",
        verbatim_text=(
            "Every bank shall file with the Treasury Department, to the "
            "extent and in the manner required by this section, a report of "
            "any suspicious transaction relevant to a possible violation of "
            "law or regulation."
        ),
        actor="the bank",
        modality="mandatory",
        action="file a SAR for suspicious transactions",
        obligation_type="reporting",
        normalized_statement="Banks must file a SAR for suspicious transactions.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "A bank may also file with the Treasury Department by using the "
            "Suspicious Activity Report specified in paragraph (b)(1) of this "
            "section or otherwise, a report of any suspicious transaction "
            "that it believes is relevant to the possible violation of any "
            "law or regulation but whose reporting is not required by this "
            "section."
        ),
        actor="the bank",
        modality="permitted",
        action="voluntarily file a SAR for transactions not required to be reported",
        obligation_type="reporting",
        normalized_statement="Banks may voluntarily file a SAR even when not required.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "A suspicious transaction shall be reported by completing a "
            "Suspicious Activity Report (“SAR”), and collecting and "
            "maintaining supporting documentation as required by paragraph "
            "(d) of this section."
        ),
        actor="the bank",
        modality="mandatory",
        action="complete a SAR and collect/maintain supporting documentation",
        obligation_type="reporting",
        normalized_statement="A SAR must be filed by completing the SAR form with supporting documentation.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "The SAR shall be filed with FinCEN in a central location, to be "
            "determined by FinCEN, as indicated in the instructions to the SAR."
        ),
        actor="the bank",
        modality="mandatory",
        action="file the SAR with FinCEN at the designated location",
        obligation_type="reporting",
        normalized_statement="The SAR must be filed with FinCEN at its designated location.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "A bank is required to file a SAR no later than 30 calendar days "
            "after the date of initial detection by the bank of facts that "
            "may constitute a basis for filing a SAR."
        ),
        actor="the bank",
        modality="mandatory",
        deadline="30 calendar days after initial detection",
        action="file the SAR within the deadline",
        obligation_type="reporting",
        normalized_statement="The SAR must be filed within 30 calendar days of initial detection.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "If no suspect was identified on the date of the detection of the "
            "incident requiring the filing, a bank may delay filing a SAR for "
            "an additional 30 calendar days to identify a suspect."
        ),
        actor="the bank",
        modality="permitted",
        trigger="no suspect identified on date of detection",
        deadline="an additional 30 calendar days",
        action="delay SAR filing to identify a suspect",
        obligation_type="reporting",
        normalized_statement="The bank may delay SAR filing by 30 more days to identify a suspect.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "In no case shall reporting be delayed more than 60 calendar days "
            "after the date of initial detection of a reportable transaction."
        ),
        actor="the bank",
        modality="prohibited",
        deadline="60 calendar days after initial detection",
        action="delay SAR filing beyond 60 calendar days",
        obligation_type="reporting",
        normalized_statement="SAR filing must not be delayed beyond 60 calendar days after detection.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "In situations involving violations that require immediate "
            "attention, such as, for example, ongoing money laundering "
            "schemes, the bank shall immediately notify, by telephone, an "
            "appropriate law enforcement authority in addition to filing "
            "timely a SAR."
        ),
        actor="the bank",
        modality="mandatory",
        trigger="violations requiring immediate attention",
        deadline="immediately",
        action="notify law enforcement by telephone in addition to filing a SAR",
        obligation_type="reporting",
        normalized_statement="Urgent violations require immediate telephone notice to law enforcement plus a SAR.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "A bank is not required to file a SAR for a robbery or burglary "
            "committed or attempted that is reported to appropriate law "
            "enforcement authorities, or for lost, missing, counterfeit, or "
            "stolen securities with respect to which the bank files a report "
            "pursuant to the reporting requirements of 17 CFR 240.17f-1."
        ),
        actor="the bank",
        modality="conditional",
        trigger="robbery/burglary reported to law enforcement, or securities loss reported under 17 CFR 240.17f-1",
        action="the SAR filing requirement does not apply",
        obligation_type="reporting",
        normalized_statement="SAR filing is not required for certain reported robberies/burglaries or securities losses.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "A bank shall maintain a copy of any SAR filed and the original "
            "or business record equivalent of any supporting documentation "
            "for a period of five years from the date of filing the SAR."
        ),
        actor="the bank",
        modality="mandatory",
        deadline="five years from the date of filing",
        action="maintain a copy of the SAR and supporting documentation",
        obligation_type="recordkeeping",
        normalized_statement="SARs and supporting documentation must be retained for 5 years.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "A bank shall make all supporting documentation available to "
            "FinCEN or any Federal, State, or local law enforcement agency, "
            "or any Federal regulatory authority that examines the bank for "
            "compliance with the Bank Secrecy Act, or any State regulatory "
            "authority administering a State law that requires the bank to "
            "comply with the Bank Secrecy Act or otherwise authorizes the "
            "State authority to ensure that the institution complies with "
            "the Bank Secrecy Act, upon request."
        ),
        actor="the bank",
        modality="mandatory",
        trigger="upon request",
        action="make SAR supporting documentation available to authorized authorities",
        obligation_type="recordkeeping",
        normalized_statement="SAR supporting documentation must be made available to authorized authorities upon request.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "A SAR, and any information that would reveal the existence of a "
            "SAR, are confidential and shall not be disclosed except as "
            "authorized in this paragraph (e)."
        ),
        actor="the bank",
        modality="prohibited",
        action="disclose a SAR or its existence except as authorized",
        obligation_type="other",
        normalized_statement="SARs are confidential and disclosure is prohibited except as authorized.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "No bank, and no director, officer, employee, or agent of any "
            "bank, shall disclose a SAR or any information that would reveal "
            "the existence of a SAR."
        ),
        actor="the bank and its directors, officers, employees, and agents",
        modality="prohibited",
        action="disclose a SAR or information revealing its existence",
        obligation_type="other",
        normalized_statement="Banks and their personnel must not disclose a SAR or its existence.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "Any bank, and any director, officer, employee, or agent of any "
            "bank that is subpoenaed or otherwise requested to disclose a SAR "
            "or any information that would reveal the existence of a SAR, "
            "shall decline to produce the SAR or such information, citing "
            "this section and 31 U.S.C. 5318(g)(2)(A)(i), and shall notify "
            "FinCEN of any such request and the response thereto."
        ),
        actor="the bank and its directors, officers, employees, and agents",
        modality="mandatory",
        trigger="subpoenaed or otherwise requested to disclose a SAR",
        action="decline to produce the SAR and notify FinCEN of the request",
        obligation_type="other",
        normalized_statement="If subpoenaed for a SAR, the bank must decline and notify FinCEN.",
    ),
    dict(
        section="1020.320",
        verbatim_text=(
            "A Federal, State, local, territorial, or Tribal government "
            "authority, or any director, officer, employee, or agent of any "
            "of the foregoing, shall not disclose a SAR, or any information "
            "that would reveal the existence of a SAR, except as necessary "
            "to fulfill official duties consistent with Title II of the Bank "
            "Secrecy Act."
        ),
        actor="government authorities and their officials",
        modality="prohibited",
        action="disclose a SAR except as necessary for official duties",
        obligation_type="other",
        normalized_statement="Government authorities must not disclose a SAR except for official duties.",
    ),
    dict(
        section="1020.320",
        verbatim_text="Banks shall be examined by FinCEN or its delegatees for compliance with this section.",
        actor="FinCEN or its delegatees",
        modality="mandatory",
        action="examine banks for SAR compliance",
        obligation_type="other",
        normalized_statement="FinCEN or its delegatees must examine banks for SAR-rule compliance.",
    ),
]

# ---------------------------------------------------------------------------
# 31 CFR 1010.410 - Records to be made and retained / Travel Rule
# ---------------------------------------------------------------------------
GOLD_ENTRIES += [
    dict(
        section="1010.410",
        verbatim_text=(
            "A record of each extension of credit in an amount in excess of "
            "$10,000, except an extension of credit secured by an interest in "
            "real property, which record shall contain the name and address "
            "of the person to whom the extension of credit is made, the "
            "amount thereof, the nature or purpose thereof, and the date "
            "thereof;"
        ),
        actor="each financial institution",
        modality="mandatory",
        trigger="extension of credit in excess of $10,000 (not secured by real property)",
        action="retain a record of the extension of credit",
        obligation_type="recordkeeping",
        normalized_statement="Financial institutions must retain records of credit extensions over $10,000.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "A record of each advice, request, or instruction received or "
            "given regarding any transaction resulting (or intended to result "
            "and later canceled if such a record is normally made) in the "
            "transfer of currency or other monetary instruments, funds, "
            "checks, investment securities, or credit, of more than $10,000 "
            "to or from any person, account, or place outside the United States."
        ),
        actor="each financial institution",
        modality="mandatory",
        trigger="advice/request/instruction for a transfer of more than $10,000 to/from outside the US",
        action="retain a record of the advice, request, or instruction",
        obligation_type="recordkeeping",
        normalized_statement="Financial institutions must retain records of cross-border transfer instructions over $10,000.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "A record of each advice, request, or instruction given to "
            "another financial institution or other person located within or "
            "without the United States, regarding a transaction intended to "
            "result in the transfer of funds, or of currency, other monetary "
            "instruments, checks, investment securities, or credit, of more "
            "than $10,000 to a person, account or place outside the United "
            "States."
        ),
        actor="each financial institution",
        modality="mandatory",
        trigger="instruction to another institution for a transfer of more than $10,000 outside the US",
        action="retain a record of the advice, request, or instruction given",
        obligation_type="recordkeeping",
        normalized_statement="Financial institutions must retain records of outgoing cross-border transfer instructions over $10,000.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "A record of such information for such period of time as the "
            "Secretary may require in an order issued under § 1010.370(a), "
            "not to exceed five years."
        ),
        actor="each financial institution",
        modality="conditional",
        trigger="a Secretary order issued under 31 CFR 1010.370(a)",
        deadline="up to five years, as specified by the Secretary's order",
        action="retain records as specified by the Secretary's order",
        obligation_type="recordkeeping",
        normalized_statement="Financial institutions must retain records as required by Secretary order, up to 5 years.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "For each transmittal order that it accepts as a transmittor's "
            "financial institution, a financial institution shall obtain and "
            "retain either the original or a microfilm, other copy, or "
            "electronic record of the following information relating to the "
            "transmittal order:"
        ),
        actor="the transmittor's financial institution",
        modality="mandatory",
        trigger="accepting a transmittal order as the transmittor's financial institution",
        action="obtain and retain a record of the transmittal order information",
        obligation_type="recordkeeping",
        normalized_statement="The transmittor's financial institution must retain a record of accepted transmittal order info.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "For each transmittal order that it accepts as an intermediary "
            "financial institution, a financial institution shall retain "
            "either the original or a microfilm, other copy, or electronic "
            "record of the transmittal order."
        ),
        actor="the intermediary financial institution",
        modality="mandatory",
        trigger="accepting a transmittal order as an intermediary financial institution",
        action="retain a record of the transmittal order",
        obligation_type="recordkeeping",
        normalized_statement="The intermediary financial institution must retain a record of accepted transmittal orders.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "For each transmittal order that it accepts as a recipient's "
            "financial institution, a financial institution shall retain "
            "either the original or a microfilm, other copy, or electronic "
            "record of the transmittal order."
        ),
        actor="the recipient's financial institution",
        modality="mandatory",
        trigger="accepting a transmittal order as a recipient's financial institution",
        action="retain a record of the transmittal order",
        obligation_type="recordkeeping",
        normalized_statement="The recipient's financial institution must retain a record of accepted transmittal orders.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "If the transmittal order is made in person, prior to acceptance "
            "the transmittor's financial institution shall verify the "
            "identity of the person placing the transmittal order."
        ),
        actor="the transmittor's financial institution",
        modality="conditional",
        trigger="transmittal order made in person by a non-established customer",
        deadline="prior to acceptance",
        action="verify the identity of the person placing the order",
        obligation_type="verification",
        normalized_statement="In-person transmittal orders require identity verification before acceptance.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "If it accepts the transmittal order, the transmittor's financial "
            "institution shall obtain and retain a record of the name and "
            "address, the type of identification reviewed, and the number of "
            "the identification document (e.g., driver's license), as well "
            "as a record of the person's taxpayer identification number "
            "(e.g., social security or employer identification number) or, "
            "if none, alien identification number or passport number and "
            "country of issuance, or a notation in the record of the lack "
            "thereof."
        ),
        actor="the transmittor's financial institution",
        modality="mandatory",
        trigger="transmittal order accepted from a non-established customer in person",
        action="obtain and retain identification records for the person placing the order",
        obligation_type="recordkeeping",
        normalized_statement="The institution must retain ID records for non-established customers placing in-person orders.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "If the transmittor's financial institution has knowledge that "
            "the person placing the transmittal order is not the transmittor, "
            "the transmittor's financial institution shall obtain and retain "
            "a record of the transmittor's taxpayer identification number "
            "(e.g., social security or employer identification number) or, "
            "if none, alien identification number or passport number and "
            "country of issuance, if known by the person placing the order, "
            "or a notation in the record of the lack thereof."
        ),
        actor="the transmittor's financial institution",
        modality="conditional",
        trigger="the institution knows the order-placer is not the transmittor (in-person order)",
        action="obtain and retain the transmittor's taxpayer ID information",
        obligation_type="recordkeeping",
        normalized_statement="If the order-placer isn't the transmittor, the institution must retain the transmittor's TIN if known.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "If the transmittal order accepted by the transmittor's financial "
            "institution is not made in person, the transmittor's financial "
            "institution shall obtain and retain a record of the name and "
            "address of the person placing the transmittal order, as well as "
            "the person's taxpayer identification number (e.g., social "
            "security or employer identification number) or, if none, alien "
            "identification number or passport number and country of "
            "issuance, or a notation in the record of the lack thereof, and a "
            "copy or record of the method of payment (e.g., check or credit "
            "card transaction) for the transmittal of funds."
        ),
        actor="the transmittor's financial institution",
        modality="conditional",
        trigger="transmittal order from a non-established customer, not made in person",
        action="obtain and retain identification and payment-method records",
        obligation_type="recordkeeping",
        normalized_statement="For non-in-person orders from non-established customers, ID and payment-method records must be retained.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "If the transmittor's financial institution has knowledge that "
            "the person placing the transmittal order is not the transmittor, "
            "the transmittor's financial institution shall obtain and retain "
            "a record of the transmittor's taxpayer identification number "
            "(e.g., social security or employer identification number) or, "
            "if none, alien identification number or passport number and "
            "country of issuance, if known by the person placing the order, "
            "or a notation in the record of the lack thereof."
        ),
        actor="the transmittor's financial institution",
        modality="conditional",
        trigger="the institution knows the order-placer is not the transmittor (not-in-person order)",
        action="obtain and retain the transmittor's taxpayer ID information",
        obligation_type="recordkeeping",
        normalized_statement="If the order-placer isn't the transmittor, the institution must retain the transmittor's TIN if known (not-in-person case).",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "If the proceeds are delivered in person to the recipient or its "
            "representative or agent, the recipient's financial institution "
            "shall verify the identity of the person receiving the proceeds "
            "and shall obtain and retain a record of the name and address, "
            "the type of identification reviewed, and the number of the "
            "identification document (e.g., driver's license), as well as a "
            "record of the person's taxpayer identification number (e.g., "
            "social security or employer identification number) or, if "
            "none, alien identification number or passport number and "
            "country of issuance, or a notation in the record of the lack "
            "thereof."
        ),
        actor="the recipient's financial institution",
        modality="conditional",
        trigger="proceeds delivered in person to a non-established-customer recipient",
        action="verify identity and retain identification records",
        obligation_type="verification",
        normalized_statement="In-person proceeds delivery to a non-established customer requires ID verification and recordkeeping.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "If the recipient's financial institution has knowledge that the "
            "person receiving the proceeds is not the recipient, the "
            "recipient's financial institution shall obtain and retain a "
            "record of the recipient's name and address, as well as the "
            "recipient's taxpayer identification number (e.g., social "
            "security or employer identification number) or, if none, alien "
            "identification number or passport number and country of "
            "issuance, if known by the person receiving the proceeds, or a "
            "notation in the record of the lack thereof."
        ),
        actor="the recipient's financial institution",
        modality="conditional",
        trigger="the institution knows the person receiving proceeds is not the recipient",
        action="obtain and retain the recipient's taxpayer ID information",
        obligation_type="recordkeeping",
        normalized_statement="If the proceeds-receiver isn't the recipient, the institution must retain the recipient's TIN if known.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "If the proceeds are delivered other than in person, the "
            "recipient's financial institution shall retain a copy of the "
            "check or other instrument used to effect payment, or the "
            "information contained thereon, as well as the name and address "
            "of the person to which it was sent."
        ),
        actor="the recipient's financial institution",
        modality="conditional",
        trigger="proceeds delivered other than in person",
        action="retain a copy of the payment instrument and recipient address",
        obligation_type="recordkeeping",
        normalized_statement="Non-in-person proceeds delivery requires retaining the payment instrument and address.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "The information that a transmittor's financial institution must "
            "retain under paragraphs (e)(1)(i) and (e)(2) of this section "
            "shall be retrievable by the transmittor's financial institution "
            "by reference to the name of the transmittor."
        ),
        actor="the transmittor's financial institution",
        modality="mandatory",
        action="make retained transmittor records retrievable by transmittor name",
        obligation_type="recordkeeping",
        normalized_statement="Transmittor records must be retrievable by the transmittor's name.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "The information that a recipient's financial institution must "
            "retain under paragraphs (e)(1)(iii) and (e)(3) of this section "
            "shall be retrievable by the recipient's financial institution by "
            "reference to the name of the recipient."
        ),
        actor="the recipient's financial institution",
        modality="mandatory",
        action="make retained recipient records retrievable by recipient name",
        obligation_type="recordkeeping",
        normalized_statement="Recipient records must be retrievable by the recipient's name.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "Where verification is required under paragraphs (e)(2) and "
            "(e)(3) of this section, a financial institution shall verify a "
            "person's identity by examination of a document (other than a "
            "customer signature card), preferably one that contains the "
            "person's name, address, and photograph, that is normally "
            "acceptable by financial institutions as a means of "
            "identification when cashing checks for persons other than "
            "established customers."
        ),
        actor="the financial institution",
        modality="mandatory",
        trigger="identity verification is required under (e)(2) or (e)(3)",
        action="verify identity by examination of an acceptable identification document",
        obligation_type="verification",
        normalized_statement="Required identity verification must use an acceptable identification document.",
    ),
    dict(
        section="1010.410",
        verbatim_text="The following transmittals of funds are not subject to the requirements of this section:",
        actor="the financial institution",
        modality="conditional",
        trigger="transmittor and recipient are both specified categories of institutions/government entities",
        action="apply the recordkeeping exemption",
        obligation_type="recordkeeping",
        normalized_statement="Transmittals between specified institution/government categories are exempt from this section.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "A transmittor's financial institution shall include in a "
            "transmittal order, at the time it is sent to a receiving "
            "financial institution, the following information:"
        ),
        actor="the transmittor's financial institution",
        modality="mandatory",
        trigger="transmittal of funds of $3,000 or more",
        action="include required information in the transmittal order",
        obligation_type="other",
        normalized_statement="The transmittor's financial institution must include required Travel Rule information in transmittal orders.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "A receiving financial institution that acts as an intermediary "
            "financial institution, if it accepts a transmittal order, shall "
            "include in a corresponding transmittal order at the time it is "
            "sent to the next receiving financial institution, the following "
            "information, if received from the sender:"
        ),
        actor="the intermediary financial institution",
        modality="mandatory",
        trigger="accepting a transmittal order as an intermediary, of $3,000 or more",
        action="include required information in the forwarded transmittal order",
        obligation_type="other",
        normalized_statement="Intermediary financial institutions must pass forward required Travel Rule information.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "A transmittor's financial institution will be deemed to be in "
            "compliance with the provisions of paragraph (f)(1) of this "
            "section if it:"
        ),
        actor="the transmittor's financial institution",
        modality="conditional",
        trigger="pre-Fedwire-conversion safe harbor conditions are met",
        action="qualify for the (f)(1) compliance safe harbor",
        obligation_type="other",
        normalized_statement="A transmittor's financial institution may satisfy (f)(1) via the pre-conversion safe harbor.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "An intermediary financial institution will be deemed to be in "
            "compliance with the provisions of paragraph (f)(2) of this "
            "section if it:"
        ),
        actor="the intermediary financial institution",
        modality="conditional",
        trigger="pre-Fedwire-conversion safe harbor conditions are met",
        action="qualify for the (f)(2) compliance safe harbor",
        obligation_type="other",
        normalized_statement="An intermediary financial institution may satisfy (f)(2) via the pre-conversion safe harbor.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "Any information requested under paragraph (f)(3)(i)(B) or "
            "(f)(3)(ii)(B) of this section shall be treated by the "
            "requesting institution, once received, as if it had been "
            "included in the transmittal order to which such information "
            "relates."
        ),
        actor="the requesting financial institution",
        modality="mandatory",
        action="treat later-received requested information as part of the original transmittal order",
        obligation_type="other",
        normalized_statement="Information later supplied under the safe harbor is treated as part of the original order.",
    ),
    dict(
        section="1010.410",
        verbatim_text=(
            "The requirements of this paragraph (f) shall not apply to "
            "transmittals of funds that are listed in paragraph (e)(6) of "
            "this section or § 1020.410(a)(6) of this chapter."
        ),
        actor="the financial institution",
        modality="conditional",
        trigger="transmittal is listed in the (e)(6) or §1020.410(a)(6) exception lists",
        action="apply the paragraph (f) exemption",
        obligation_type="other",
        normalized_statement="Paragraph (f)'s information-inclusion requirements do not apply to listed exempt transmittals.",
    ),
]
