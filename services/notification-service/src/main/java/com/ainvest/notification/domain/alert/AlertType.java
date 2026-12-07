package com.ainvest.notification.domain.alert;

public enum AlertType {
    // a fixed payment is due in the next few days ("2 gün sonra kira ödemen var")
    PAYMENT_DUE,
    // the forecast cannot cover a payment in the coming months ("böyle giderse 3 ay sonra kredini ödeyemeyeceksin")
    SHORTFALL_RISK,
    // the planned monthly outflow is bigger than the income
    MONTHLY_DEFICIT,
    // this month's recorded spending passed the limit
    BUDGET_EXCEEDED,
    // this month's recorded spending is at 80 % of the limit or more
    BUDGET_NEAR,
    // one recorded spending is big compared with the limit (or the income)
    LARGE_SPENDING,
    // the profile has no due days or no income day: the warnings can't be precise yet
    SETUP
}
