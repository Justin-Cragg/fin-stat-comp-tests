"""Engagement 4 - Whitcombe family group. Single source of truth for all numbers.
Debit = positive, credit = negative. All amounts NZ$ whole dollars."""
from collections import OrderedDict

R25, R26, RAVG, RHIST = 0.5680, 0.5800, 0.5750, 0.6100   # NZD->USD
EUR_INV, EUR26 = 0.5450, 0.5300                           # NZD->EUR

# account: code -> (name, section, fs_line)
# sections: REV COS OI EXP TAX | CA NCA CL NCL EQ DIST
def coa(rows):
    return OrderedDict((r[0], r[1:]) for r in rows)

# ---------------------------------------------------------------- WJL
WJL_COA = coa([
 ("1000","Bank - Kahu Bank cheque account","CA","Cash and cash equivalents"),
 ("1005","Bank - Kahu Bank USD account (NZD equiv.)","CA","Cash and cash equivalents"),
 ("1010","Bank - Kahu Bank business saver","CA","Cash and cash equivalents"),
 ("1100","Accounts receivable","CA","Trade and other receivables"),
 ("1110","Provision for doubtful debts","CA","Trade and other receivables"),
 ("1200","Inventory - raw materials","CA","Inventories"),
 ("1210","Work in progress","CA","Inventories"),
 ("1300","Prepayments","CA","Trade and other receivables"),
 ("1500","Plant & machinery - cost","NCA","Property, plant and equipment"),
 ("1510","Plant & machinery - accum. depreciation","NCA","Property, plant and equipment"),
 ("1520","Motor vehicles - cost","NCA","Property, plant and equipment"),
 ("1530","Motor vehicles - accum. depreciation","NCA","Property, plant and equipment"),
 ("1540","Office equipment & furniture - cost","NCA","Property, plant and equipment"),
 ("1550","Office equipment & furniture - accum. depreciation","NCA","Property, plant and equipment"),
 ("1600","Software - cost","NCA","Intangible assets"),
 ("1610","Software - accum. amortisation","NCA","Intangible assets"),
 ("2000","Accounts payable","CL","Trade and other payables"),
 ("2010","Accounts payable - Whitcombe Property Ltd","CL","Amounts owing to related parties"),
 ("2100","GST payable","CL","GST payable"),
 ("2110","PAYE & deductions payable","CL","Employee entitlements"),
 ("2120","Holiday pay accrual","CL","Employee entitlements"),
 ("2130","Accrued expenses","CL","Trade and other payables"),
 ("2140","Dividend RWT payable","CL","Trade and other payables"),
 ("2200","Income tax payable / (refundable)","CL","Income tax payable"),
 ("2300","Current account - Whitcombe Family Trust","CL","Amounts owing to related parties"),
 ("2400","Term loan - Kahu Finance (vehicles)","NCL","Term loan"),
 ("3000","Share capital","EQ","Share capital"),
 ("3100","Retained earnings","EQ","Retained earnings"),
 ("3200","Dividends paid","DIST","Dividends"),
 ("4000","Sales","REV","Sales"),
 ("4100","Sundry income","OI","Sundry income"),
 ("4110","Interest received","OI","Interest received"),
 ("4120","Gain on disposal of fixed assets","OI","Gain on disposal of fixed assets"),
 ("5000","Purchases - materials & hardware","COS","Purchases"),
 ("5010","Stock movement","COS","Stock movement"),
 ("5020","Wages - production","COS","Wages - production"),
 ("5030","Freight inwards","COS","Freight inwards"),
 ("6000","Accounting fees","EXP",""),("6010","ACC levies","EXP",""),
 ("6020","Advertising","EXP",""),("6030","Amortisation - software","EXP",""),
 ("6040","Bad debts","EXP",""),("6050","Bank fees","EXP",""),
 ("6060","Computer expenses","EXP",""),("6070","Consumables","EXP",""),
 ("6080","Depreciation","EXP",""),("6090","Entertainment","EXP",""),
 ("6100","Equipment hire","EXP",""),("6110","Foreign exchange (gain)/loss","EXP",""),
 ("6120","General expenses","EXP",""),("6130","Insurance","EXP",""),
 ("6140","Interest expense","EXP",""),("6150","KiwiSaver employer contributions","EXP",""),
 ("6160","Legal fees","EXP",""),("6170","Light, power & heating","EXP",""),
 ("6180","Motor vehicle expenses","EXP",""),("6190","Rent - 18 Quarry Road","EXP",""),
 ("6200","Repairs & maintenance","EXP",""),("6210","Subscriptions","EXP",""),
 ("6220","Telephone & internet","EXP",""),("6230","Wages - administration","EXP",""),
 ("9000","Income tax expense","TAX","Income tax expense"),
])

WJL_PY = {  # final 31/3/2025 balance sheet (RE derived)
 "1000":84250,"1005":round(12000/R25),"1010":40000,"1100":268400,"1110":-8000,
 "1200":98500,"1210":61200,"1300":6800,"1500":612000,"1510":-341600,
 "1520":148000,"1530":-71300,"1540":32500,"1550":-24100,
 "2000":-142300,"2100":-18640,"2110":-14820,"2120":-38900,"2130":-9500,
 "2200":-12410,"2400":-46000,"3000":-100000,
}
WJL_PY_PL = {  # FY2025 final P&L
 "4000":-1998400,"4100":-2300,"4110":-1450,"5000":781200,"5010":-7400,
 "5020":571800,"5030":28700,"6000":13800,"6010":8900,"6020":8700,"6040":1200,
 "6050":1950,"6060":4100,"6070":25900,"6080":58400,"6090":3100,"6110":-310,
 "6120":4300,"6130":17600,"6140":5100,"6150":19900,"6160":2100,"6170":35600,
 "6180":39800,"6190":92400,"6200":19800,"6210":2200,"6220":6000,"6230":174200,
}
WJL_PY_DIV = 54000

WJL_CY_UNADJ = {
 "1005":31200,"1010":40000,"1100":297650,"1110":-8000,"1200":98500,"1210":61200,
 "1300":6800,"1500":698000,"1510":-341600,"1520":148000,"1530":-71300,
 "1540":35700,"1550":-24100,"2000":-158940,"2100":-21385,"2110":-15400,
 "2120":-38900,"2130":-9500,"2140":-5000,"2200":30000,"2300":-12000,
 "2400":-28000,"3000":-100000,"3200":72000,
 "4000":-2184600,"4100":-14000,"4110":-1100,"5000":846000,"5020":612400,
 "5030":31400,"6000":14500,"6010":9600,"6020":9800,"6050":2100,"6060":28400,
 "6070":27600,"6090":3600,"6100":10350,"6120":4800,"6130":18900,"6140":3900,
 "6150":21300,"6160":3200,"6170":38200,"6180":41600,"6190":88000,"6200":22400,
 "6210":2400,"6220":6300,"6230":186000,
}

# Fixed asset register (DV, IRD rates; part-year by whole months owned)
WJL_FAR = [  # id, desc, class, acquired, cost, open_accum, rate, months_cy, disposed
 ("PM01","CNC router - Homag-style 5-axis","P&M","2019-05-14",248000,118400,0.13,12,None),
 ("PM02","Edgebander EB-300","P&M","2016-08-02",145000,96300,0.13,12,None),
 ("PM03","Panel saw (original)","P&M","2014-03-20",78000,58900,0.13,12,None),
 ("PM04","Dust extraction system","P&M","2018-02-11",64000,33800,0.10,12,None),
 ("PM05","Spray booth","P&M","2017-10-05",52000,24300,0.10,12,None),
 ("PM06","Hand & power tools pool","P&M","various",25000,9900,0.25,12,None),
 ("PM07","CNC beam/panel saw PS-2200","P&M","2025-12-08",86000,0,0.13,4,None),
 ("MV01","Isuzu NPR truck","MV","2021-06-30",72000,30100,0.30,12,None),
 ("MV02","Nissan Navara ute (2017)","MV","2017-04-12",38000,31200,0.30,0,"2025-09-30"),
 ("MV03","Ford Ranger ute (2023)","MV","2023-03-01",38000,10000,0.30,12,None),
 ("OE01","Computers & IT pool","OE","various",18500,15800,0.50,12,None),
 ("OE02","Office furniture & fit-out","OE","various",14000,8300,0.16,12,None),
 ("OE03","Laptop - Dell Latitude (estimator)","OE","2025-11-17",3200,0,0.50,5,None),
 ("SW01","JoinCAD Pro perpetual licence","SW","2025-08-04",24000,0,0.50,8,None),
]
def py_asset(a):
    return a[3][:1].isdigit() is False or a[3] < "2025-04-01"
def far_py_dep(a):
    nbv = a[4]-a[5]; return round(nbv/(1-a[6])) - nbv
def wjl_py_dep_by_class():
    d = {}
    for a in WJL_FAR:
        if py_asset(a): d[a[2]] = d.get(a[2],0) + far_py_dep(a)
    return d
def far_dep(a):
    _,_,_,_,cost,acc,rate,m,disp = a
    if disp: return 0
    return round((cost-acc)*rate*m/12)

WJL_PY_PL["6080"] = sum(wjl_py_dep_by_class().values())
UTE_PROCEEDS = 14000
STOCK_RM, STOCK_WIP = 104300, 82100
HOLIDAY_PAY = 44650
PREPAY = 7250
USD_BANK = 18500
EUR_PAYABLE = 14200
FX_USD_GAIN = round(USD_BANK/R26) - 31200
FX_EUR_LOSS = round(EUR_PAYABLE/EUR26) - round(EUR_PAYABLE/EUR_INV)
KOWHAI = 6900

def wjl_ajes():
    dep_pm = sum(far_dep(a) for a in WJL_FAR if a[2]=="P&M")
    dep_mv = sum(far_dep(a) for a in WJL_FAR if a[2]=="MV")
    dep_oe = sum(far_dep(a) for a in WJL_FAR if a[2]=="OE")
    amort = sum(far_dep(a) for a in WJL_FAR if a[2]=="SW")
    nav = [a for a in WJL_FAR if a[0]=="MV02"][0]
    gain = UTE_PROCEEDS-(nav[4]-nav[5])
    j = [
     ("WJL-01","Accrue March 2026 rent invoice from Whitcombe Property Ltd (INV-0312, dated 31/3/26) not entered by bookkeeper",
      [("6190",8000),("2100",1200),("2010",-9200)],"Related party"),
     ("WJL-02","Closing stock per physical count 31/3/26 (raw materials per count detail $104,300 - NOT summary sheet $114,300; WIP per job schedule $82,100)",
      [("1200",STOCK_RM-98500),("1210",STOCK_WIP-61200),("5010",-(STOCK_RM-98500+STOCK_WIP-61200))],"Inventory"),
     ("WJL-03","Disposal of Nissan Navara 30/9/25 - remove cost/accum dep, reclass proceeds from sundry income",
      [("4100",UTE_PROCEEDS),("1530",nav[5]),("1520",-nav[4]),("4120",-gain)],"Fixed assets"),
     ("WJL-04","Capitalise JoinCAD Pro licence expensed to computer expenses",
      [("1600",24000),("6060",-24000)],"Intangibles"),
     ("WJL-05","Depreciation & amortisation FY2026 per fixed asset register",
      [("6080",dep_pm+dep_mv+dep_oe),("6030",amort),("1510",-dep_pm),("1530",-dep_mv),("1550",-dep_oe),("1610",-amort)],"Fixed assets"),
     ("WJL-06","Write off Kowhai Homes Ltd (in liquidation) debt incl. GST bad-debt adjustment",
      [("6040",6000),("2100",900),("1100",-KOWHAI)],"Receivables"),
     ("WJL-07","Holiday pay accrual to payroll report 31/3/26",
      [("6230",HOLIDAY_PAY-38900),("2120",-(HOLIDAY_PAY-38900))],"Accruals"),
     ("WJL-08","Reverse FY2025 accrual (invoice paid & expensed in FY2026); accrue FY2026 accounting fee $8,500 and March power $2,700",
      [("2130",9500),("6000",-9500),("6000",8500),("6170",2700),("2130",-11200)],"Accruals"),
     ("WJL-09","Insurance prepayment to schedule",
      [("1300",PREPAY-6800),("6130",-(PREPAY-6800))],"Prepayments"),
     ("WJL-10","Year-end FX revaluation: USD account (USD18,500 @0.5800) and Brunnwald EUR14,200 payable (@0.5300)",
      [("1005",FX_USD_GAIN),("6110",-FX_USD_GAIN),("6110",FX_EUR_LOSS),("2000",-FX_EUR_LOSS)],"Foreign currency"),
    ]
    return j

# ---------------------------------------------------------------- WPL (LTC)
WPL_COA = coa([
 ("1000","Bank - Kahu Bank business account","CA","Cash and cash equivalents"),
 ("1100","Accounts receivable - Whitcombe Joinery Ltd","CA","Amounts owing by related parties"),
 ("1500","Land - 18 Quarry Road, Richmond","NCA","Investment property"),
 ("1510","Buildings - 18 Quarry Road, Richmond","NCA","Investment property"),
 ("1520","Building fit-out - cost","NCA","Property, plant and equipment"),
 ("1530","Building fit-out - accum. depreciation","NCA","Property, plant and equipment"),
 ("2100","GST payable","CL","GST payable"),
 ("2130","Accrued expenses","CL","Trade and other payables"),
 ("2400","Mortgage - Kahu Bank","NCL","Term loan"),
 ("2500","Loan - Whitcombe Family Trust","NCL","Loan from related party"),
 ("3000","Share capital","EQ","Share capital"),
 ("3300","Owner current account - Mark Whitcombe","EQ","Owners' current accounts"),
 ("3310","Owner current account - Helen Whitcombe","EQ","Owners' current accounts"),
 ("4000","Rent received - Whitcombe Joinery Ltd","REV","Rent received"),
 ("6000","Accounting fees","EXP",""),("6050","Bank fees","EXP",""),
 ("6080","Depreciation - fit-out","EXP",""),("6130","Insurance","EXP",""),
 ("6140","Interest - Kahu Bank mortgage","EXP",""),("6145","Interest - Whitcombe Family Trust","EXP",""),
 ("6170","Rates","EXP",""),("6200","Repairs & maintenance","EXP",""),
])
WPL_PY = {"1000":22600,"1500":480000,"1510":910000,"1520":64000,"1530":-22400,
          "2100":-3600,"2130":-2500,"2400":-540000,"2500":-350000,"3000":-100}
WPL_PY_PL = {"4000":-92400,"6000":2500,"6050":110,"6080":4622,"6130":6100,
             "6140":35800,"6145":21000,"6170":9300,"6200":2400}
WPL_PY_DRAW = 6000  # each owner FY2025
WPL_CY_DRAW = 4000
WPL_CY_UNADJ = {"1100":9200,"1500":480000,"1510":910000,"1520":64000,"1530":-22400,
                "2100":-4140,"2400":-520000,"2500":-350000,"3000":-100,
                "4000":-96000,"6050":120,"6130":6400,"6140":32400,"6145":21000,
                "6170":9800,"6200":3100}
WPL_FITOUT_RATE = 0.10
def wpl_ajes(tb_before_alloc_profit=None):
    dep = round((64000-22400)*WPL_FITOUT_RATE)
    return [
     ("WPL-01","Depreciation on building fit-out 10% DV (buildings 0% from 2024-25)",[("6080",dep),("1530",-dep)],"Fixed assets"),
     ("WPL-02","Accrue FY2026 accounting fee",[("6000",2800),("2130",-2800)],"Accruals"),
    ]

# ---------------------------------------------------------------- WFT (Trust)
WFT_COA = coa([
 ("1000","Bank - Kahu Bank trust account","CA","Cash and cash equivalents"),
 ("1010","Term deposit - Kahu Bank","CA","Term deposits"),
 ("1020","Harbour Brokerage USD cash (NZD equiv.)","CA","Cash and cash equivalents"),
 ("1100","Receivable - Whitcombe Joinery Ltd (current account)","CA","Amounts owing by related parties"),
 ("1150","RWT & foreign tax credits","CA","Income tax refundable"),
 ("1200","Beneficiary current account - Sophie Whitcombe","CA","Beneficiary current accounts (advances)"),
 ("1500","Global equity ETF portfolio - Harbour Brokerage (market value)","NCA","Investments at fair value"),
 ("1510","Shares in Whitcombe Joinery Ltd (100,000 shares at cost)","NCA","Investment in related company"),
 ("1520","Loan - Whitcombe Property Ltd","NCA","Loan to related party"),
 ("1530","Residential property - 12 Kereru Lane, Mapua (cost)","NCA","Property"),
 ("2130","Accrued expenses","CL","Trade and other payables"),
 ("2200","Income tax payable / (refundable)","CL","Income tax payable"),
 ("2300","Beneficiary current account - Helen Whitcombe","CL","Beneficiary current accounts"),
 ("2310","Beneficiary current account - Ava Whitcombe","CL","Beneficiary current accounts"),
 ("2400","Settlor loan - Mark & Helen Whitcombe","NCL","Settlor loan"),
 ("3000","Trust capital - initial settlement","EQ","Trust capital"),
 ("3050","Capital reserve - debt forgiveness by settlors","EQ","Capital reserve"),
 ("3100","Accumulated trust funds","EQ","Accumulated trust funds"),
 ("3200","Beneficiary distributions","DIST","Beneficiary distributions"),
 ("4000","Dividends - Whitcombe Joinery Ltd","REV","Dividends - Whitcombe Joinery Ltd"),
 ("4010","Interest - term deposit","REV","Interest - term deposit"),
 ("4020","Interest - Whitcombe Property Ltd","REV","Interest - Whitcombe Property Ltd"),
 ("4030","Foreign dividends (gross)","REV","Foreign dividends"),
 ("4040","Unrealised gain on investments","OI","Unrealised gain on investments"),
 ("6000","Accounting fees","EXP",""),("6050","Bank & brokerage fees","EXP",""),
 ("6110","Foreign exchange (gain)/loss","EXP",""),("6160","Legal fees","EXP",""),
 ("6240","Trustee fees - Tasman Independent Trustees","EXP",""),
 ("9000","Income tax expense (trustee)","TAX","Income tax expense"),
])
WFT_PY = {"1000":18400,"1010":120000,"1020":round(2400/R25),"1200":8000,
          "1500":round(71400/R25),"1510":100000,"1520":350000,"1530":720000,
          "2130":-3500,"2200":-4820,"2300":-32000,"2400":-420000,"3000":-10}
WFT_PY_PL = {"4000":-54000,"4010":-5600,"4020":-21000,"4030":-1900,"4040":-8900,
             "6000":4300,"6050":160,"6110":-120,"6240":3500,"9000":4820}
WFT_PY_DIST = {"Helen Whitcombe":32000,"Sophie Whitcombe":20000}
ETF_USD_26 = 78900
USD_CASH_25, FDIV_USD, FWHT_USD = 2400, 1180, 177
FDIV_NZD = round(FDIV_USD/RAVG); FWHT_NZD = round(FWHT_USD/RAVG)
USD_CASH_26 = USD_CASH_25 + FDIV_USD - FWHT_USD
FX_CASH = round(USD_CASH_26/R26) - (round(USD_CASH_25/R25) + FDIV_NZD - FWHT_NZD)  # +gain
ETF_BK = round(ETF_USD_26/RHIST); ETF_OK = round(ETF_USD_26/R26)
TD_INT, TD_RWT = 4800, 1584
WFT_CY_UNADJ = {"1010":120000,"1020":round(USD_CASH_26/R26),"1150":TD_RWT+FWHT_NZD,
                "1200":8000+6500,"1500":ETF_BK,"1510":100000,"1520":350000,"1530":720000,
                "2400":-420000,"3000":-10,
                "4000":-55000,"4010":-TD_INT,"4020":-21000,"4030":-FDIV_NZD,
                "4040":-(ETF_BK-round(71400/R25)),"6000":4600,"6050":180,"6110":-FX_CASH,
                "6160":1250}
WFT_DIST = {"Helen Whitcombe":30000,"Sophie Whitcombe":20000,"Ava Whitcombe":5000}
FDR = round(0.05*round(71400/R25))
def wft_ajes_pre_tax():
    return [
     ("WFT-01","Record full dividend declared by Whitcombe Joinery Ltd 28/3/26: $72,000 cash dividend (RWT $5,000 withheld; $12,000 credited to trust current account in WJL). Bookkeeper recorded only $55,000 cash received. Imputation credits $28,000 memo only.",
      [("1100",12000),("1150",5000),("4000",-17000)],"Related party"),
     ("WFT-02","Revalue ETF portfolio USD78,900 at closing rate 0.5800 (bookkeeper used historic 0.6100)",
      [("1500",ETF_OK-ETF_BK),("4040",-(ETF_OK-ETF_BK))],"Financial instruments / FX"),
     ("WFT-03","Accrue Tasman Independent Trustees fee FY2026 (invoice TIT-2604 dated 14/4/26)",
      [("6240",3800),("2130",-3800)],"Accruals"),
     ("WFT-04","Deed of forgiveness 15/3/26 - settlors forgive $40,000 of settlor loan (gift to trust, capital)",
      [("2400",40000),("3050",-40000)],"Equity"),
     ("WFT-05","Beneficiary distributions per trustee resolution dated 26/6/26 (FY2026 income)",
      [("3200",sum(WFT_DIST.values())),("2300",-30000),("1200",-20000),("2310",-5000)],"Distributions"),
    ]
def wft_tax(tb):
    """Trustee tax. Credits retained by trustee (no streaming per resolution)."""
    nz_div_gross = 72000 + 28000
    deductible = 3800+4600+180
    taxable = nz_div_gross + TD_INT + 21000 + FDR - deductible
    ben_income = WFT_DIST["Helen Whitcombe"] + WFT_DIST["Sophie Whitcombe"]
    trustee_income = taxable - ben_income       # Ava $5,000 is trustee income (minor beneficiary rule)
    tax = round(trustee_income*0.39)
    ic, rwt, ftc = 28000, 5000+TD_RWT, FWHT_NZD
    ftc_allowed = min(ftc, round(FDR*0.39))
    expense = tax - ic
    payable = expense - rwt - ftc_allowed
    return dict(taxable=taxable, ben_income=ben_income, trustee_income=trustee_income,
                tax=tax, ic=ic, rwt=rwt, ftc=ftc_allowed, expense=expense, payable=payable,
                nz_div_gross=nz_div_gross, deductible=deductible, fdr=FDR)

# ---------------------------------------------------------------- WHP (Partnership)
WHP_COA = coa([
 ("1000","Bank - Kahu Bank rental account","CA","Cash and cash equivalents"),
 ("1500","Land & buildings - 7 Totara Street, Stoke (cost)","NCA","Rental property"),
 ("1505","Building improvements - kitchen renovation (cost)","NCA","Rental property"),
 ("1520","Chattels - cost","NCA","Chattels"),
 ("1530","Chattels - accum. depreciation","NCA","Chattels"),
 ("2400","Mortgage - Kahu Bank","NCL","Term loan"),
 ("3000","Partner capital - Mark Whitcombe","EQ","Partners' capital"),
 ("3010","Partner capital - Helen Whitcombe","EQ","Partners' capital"),
 ("3300","Partner current account - Mark Whitcombe","EQ","Partners' current accounts"),
 ("3310","Partner current account - Helen Whitcombe","EQ","Partners' current accounts"),
 ("4000","Rent received","REV","Rent received"),
 ("6000","Accounting fees","EXP",""),("6050","Bank fees","EXP",""),
 ("6080","Depreciation - chattels","EXP",""),("6130","Insurance","EXP",""),
 ("6140","Interest - mortgage","EXP",""),("6175","Property management fees","EXP",""),
 ("6170","Rates","EXP",""),("6200","Repairs & maintenance","EXP",""),("6250","Water rates","EXP",""),
])
WHP_PY = {"1000":6300,"1500":685000,"1520":18600,"1530":-9400,"2400":-410000,
          "3000":-145000,"3010":-145000}
WHP_PY_PL = {"4000":-32240,"6000":1100,"6080":2825,"6130":1980,"6140":28700,
             "6175":2966,"6170":3300,"6200":2100,"6250":790}
WHP_PY_CONTRIB = 6000  # each partner FY2025
WHP_CY_CONTRIB = 15000
WHP_CY_UNADJ = {"1500":685000,"1520":18600,"1530":-9400,"2400":-402000,
                "3000":-145000,"3010":-145000,
                "4000":-33280,"6000":1150,"6050":60,"6130":2140,"6140":25900,
                "6175":3062,"6170":3480,"6200":21950,"6250":820}
WHP_CHATTELS = [  # id, desc, acquired, cost, open_accum, rate, months
 ("CH01","Carpets","2020-02-10",9800,5200,0.25,12),
 ("CH02","Curtains & blinds","2020-02-10",3600,1900,0.25,12),
 ("CH03","Oven & rangehood","2021-07-01",5200,2300,0.20,12),
 ("CH04","Heat pump - Fujitsu-style 7kW (installed 6/10/25)","2025-10-06",4800,0,0.20,6),
]
def whp_ajes():
    dep = sum(round((c-a)*r*m/12) for _,_,_,c,a,r,m in WHP_CHATTELS)
    return [
     ("WHP-01","Capitalise heat pump ($4,800 chattel) and kitchen renovation ($14,500 building improvement, capital) coded to repairs",
      [("1520",4800),("1505",14500),("6200",-19300)],"Fixed assets"),
     ("WHP-02","Depreciation on chattels FY2026",[("6080",dep),("1530",-dep)],"Fixed assets"),
    ]

# ---------------------------------------------------------------- helpers
def plug(bal, acct):
    bal = dict(bal); bal[acct] = bal.get(acct,0) - sum(bal.values()); return bal

def apply(tb, ajes):
    tb = dict(tb)
    for _,_,lines,_ in ajes:
        assert sum(a for _,a in lines)==0, ajes
        for c,a in lines: tb[c] = tb.get(c,0)+a
    return tb

def profit(tb, coa_):
    return -sum(v for c,v in tb.items() if coa_[c][1] in ("REV","COS","OI","EXP","TAX"))

def build():
    E = {}
    # ---- WJL
    py = dict(WJL_PY); py["3100"]=0; py = plug(py,"3100")
    py_np_pre = profit(WJL_PY_PL, WJL_COA)
    ent = WJL_PY_PL["6090"]*0.5
    py_tax = round((py_np_pre+ent)*0.28)
    py_pl = dict(WJL_PY_PL); py_pl["9000"]=py_tax
    cy = dict(WJL_CY_UNADJ); cy["3100"]=py["3100"]; cy = plug(cy,"1000")
    aj = wjl_ajes()
    adj = apply(cy, aj)
    npbt = profit(adj, WJL_COA)
    nondeduct = round(adj["6090"]*0.5)
    taxable = npbt + nondeduct
    tax = round(taxable*0.28)
    aj.append(("WJL-11",f"Income tax expense FY2026: 28% x taxable income ${taxable:,} (NPBT ${npbt:,} + 50% entertainment ${nondeduct:,})",
               [("9000",tax),("2200",-tax)],"Tax"))
    adj = apply(cy, aj)
    E["WJL"] = dict(coa=WJL_COA, py=py, py_pl=py_pl, py_div=WJL_PY_DIV, cy=cy, ajes=aj, adj=adj,
                    tax=dict(npbt=npbt, nondeduct=nondeduct, taxable=taxable, tax=tax, prov=30000,
                             payable=tax-30000, py_tax=py_tax, py_np_pre=py_np_pre, py_prov=py_tax-12410))
    # ---- WPL
    py = dict(WPL_PY); each = sum(py.values())//2
    py["3300"]=-each; py = plug(py,"3310")
    py_pl = dict(WPL_PY_PL)
    cy = dict(WPL_CY_UNADJ); cy["3300"]=py["3300"]+WPL_CY_DRAW; cy["3310"]=py["3310"]+WPL_CY_DRAW
    cy = plug(cy,"1000")
    aj = wpl_ajes()
    tmp = apply(cy, aj); npf = profit(tmp, WPL_COA)
    half = npf//2
    aj.append(("WPL-03",f"Allocate FY2026 net profit ${npf:,} to owners' current accounts per effective look-through interests (50/50)",
               [("3900",npf),("3300",-half),("3310",-(npf-half))],"Equity / LTC allocation"))
    # 3900 is a closing entry; represent in P&L via 'Profit allocated' - handled in FS as transfer
    E["WPL"] = dict(coa=WPL_COA, py=py, py_pl=py_pl, cy=cy, ajes=aj, npf=npf, half=half)
    # ---- WFT
    py = dict(WFT_PY); py["3100"]=0; py = plug(py,"3100")
    cy = dict(WFT_CY_UNADJ); cy["3100"]=py["3100"]; cy = plug(cy,"1000")
    aj = wft_ajes_pre_tax()
    t = wft_tax(None)
    aj.append(("WFT-06",f"Trustee income tax FY2026: 39% x trustee income ${t['trustee_income']:,} = ${t['tax']:,} less imputation credits ${t['ic']:,}",
               [("9000",t["expense"]),("2200",-t["expense"])],"Tax"))
    aj.append(("WFT-07","Transfer RWT ($6,584) and foreign tax credit ($308) to trustee tax account - net refund due",
               [("2200",t["rwt"]+t["ftc"]),("1150",-(t["rwt"]+t["ftc"]))],"Tax"))
    adj = apply(cy, aj)
    E["WFT"] = dict(coa=WFT_COA, py=py, py_pl=WFT_PY_PL, py_dist=WFT_PY_DIST, cy=cy, ajes=aj, adj=adj, tax=t)
    # ---- WHP
    py = dict(WHP_PY); py["3300"]=0; eq=-sum(py.values());
    py["3300"]=-(eq//2) if False else 0
    # partner current accounts: split the residual equally
    resid = -sum(py.values()); py["3300"]= resid//2; py = plug(py,"3310")
    cy = dict(WHP_CY_UNADJ); cy["3300"]=py["3300"]-WHP_CY_CONTRIB; cy["3310"]=py["3310"]-WHP_CY_CONTRIB
    cy = plug(cy,"1000")
    aj = whp_ajes()
    tmp = apply(cy, aj); npf = profit(tmp, WHP_COA); half = round(npf/2)
    aj.append(("WHP-03",f"Allocate FY2026 net {'profit' if npf>=0 else 'loss'} ${npf:,} to partners' current accounts 50/50 per signed partnership agreement (2018)",
               [("3900",npf),("3300",-half),("3310",-(npf-half))],"Equity / partner allocation"))
    E["WHP"] = dict(coa=WHP_COA, py=py, py_pl=WHP_PY_PL, cy=cy, ajes=aj, npf=npf, half=half)
    for k in ("WPL","WHP"):
        E[k]["coa"]["3900"]=("Profit/(loss) allocated to owners","ALLOC","Profit allocated")
        E[k]["adj"]=apply(E[k]["cy"], E[k]["ajes"])
    return E

if __name__=="__main__":
    E = build()
    for k,e in E.items():
        print("=====",k)
        for c in ("py","cy","adj"):
            print(c, "sum", sum(e[c].values()), "bank", e[c].get("1000"))
        print("profit adj", profit(e["adj"], e["coa"]))
        for j in e["ajes"]: print(" ", j[0], j[2])
    print(E["WJL"]["tax"]); print(E["WFT"]["tax"])
    print("WPL npf",E["WPL"]["npf"],"WHP npf",E["WHP"]["npf"])
    print("FX", FX_USD_GAIN, FX_EUR_LOSS, FX_CASH, ETF_BK, ETF_OK, FDR)
