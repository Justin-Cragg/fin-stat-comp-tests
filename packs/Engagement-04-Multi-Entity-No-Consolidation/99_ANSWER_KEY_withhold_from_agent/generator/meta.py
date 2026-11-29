FIRM = dict(name="Kahikatea & Rowe Chartered Accountants", short="Kahikatea & Rowe",
            addr="Level 2, 41 Hardy Street, Nelson 7010", domain="kahikatearowe.example.nz",
            partner="Rangi Kahikatea", partner_email="rangi@kahikatearowe.example.nz",
            manager="Priya Natarajan", manager_email="priya@kahikatearowe.example.nz",
            senior="Ben Ashby", senior_email="ben@kahikatearowe.example.nz")
BOOKKEEPER = dict(name="Sharon Petley", firm="Petley Bookkeeping Services", email="sharon@petleybooks.example.nz")
MARK = dict(name="Mark Whitcombe", email="mark@whitcombejoinery.example.nz")
HELEN = dict(name="Helen Whitcombe", email="helen.whitcombe@kiwimail.example.nz")
TIT = dict(name="Grant Ferris", firm="Tasman Independent Trustees Limited", email="grant.ferris@tasmantrustees.example.nz")
LAWYER = dict(name="Olivia Brandt", firm="Brandt Moana Lawyers", email="obrandt@brandtmoana.example.nz")

ENT = {
 "WJL": dict(name="Whitcombe Joinery Limited", short="Whitcombe Joinery Ltd", kind="company",
   folder="01_Whitcombe_Joinery_Ltd", ird="118-442-907", co_no="2214876", gst="2-monthly, invoice basis",
   addr="18 Quarry Road, Richmond 7020", business="Manufacture and installation of kitchen and commercial joinery",
   people=[("Director","Mark Whitcombe"),("Shareholder","Whitcombe Family Trust (100,000 ordinary shares, 100%)")],
   framework="Tax Administration (Financial Statements) Order 2014", equity_title="Statement of Changes in Equity",
   bankers="Kahu Bank, Nelson", solicitors="Brandt Moana Lawyers, Nelson"),
 "WFT": dict(name="Whitcombe Family Trust", short="Whitcombe Family Trust", kind="trust",
   folder="02_Whitcombe_Family_Trust", ird="104-338-561", gst="Not registered",
   addr="12 Kereru Lane, Mapua 7005", business="Discretionary family trust - investment holding",
   people=[("Trustee","Mark Whitcombe"),("Trustee","Helen Whitcombe"),("Independent trustee","Tasman Independent Trustees Limited"),
           ("Settlors","Mark and Helen Whitcombe"),("Discretionary beneficiaries","Mark, Helen, Sophie (b. 2006), Liam (b. 2009) and Ava (b. 12 Sept 2011) Whitcombe")],
   deed="Deed of Trust dated 14 June 2009",
   framework="Tax Administration (Financial Statements - Domestic Trusts) Order 2022", equity_title="Statement of Changes in Trust Funds",
   bankers="Kahu Bank, Nelson", solicitors="Brandt Moana Lawyers, Nelson"),
 "WPL": dict(name="Whitcombe Property Limited", short="Whitcombe Property Ltd (LTC)", kind="ltc",
   folder="03_Whitcombe_Property_Ltd_LTC", ird="121-905-344", co_no="5873122", gst="6-monthly, payments basis",
   addr="18 Quarry Road, Richmond 7020", business="Ownership and leasing of commercial property at 18 Quarry Road, Richmond (look-through company)",
   people=[("Directors","Mark Whitcombe, Helen Whitcombe"),("Shareholders / LTC owners","Mark Whitcombe 50 shares (50%), Helen Whitcombe 50 shares (50%)")],
   framework="Special purpose framework (taxation purposes and owners' use)", equity_title="Statement of Changes in Equity",
   bankers="Kahu Bank, Nelson", solicitors="Brandt Moana Lawyers, Nelson"),
 "WHP": dict(name="M & H Whitcombe Partnership", short="M & H Whitcombe Partnership", kind="partnership",
   folder="04_MH_Whitcombe_Partnership", ird="132-660-018", gst="Not registered (residential rental)",
   addr="c/- 12 Kereru Lane, Mapua 7005", business="Residential rental property at 7 Totara Street, Stoke, Nelson",
   people=[("Partners","Mark Whitcombe (50%), Helen Whitcombe (50%) per partnership agreement dated 1 August 2018")],
   framework="Special purpose framework (taxation purposes and partners' use)", equity_title="Statement of Movements in Partners' Funds",
   bankers="Kahu Bank, Nelson", solicitors="Brandt Moana Lawyers, Nelson"),
}
