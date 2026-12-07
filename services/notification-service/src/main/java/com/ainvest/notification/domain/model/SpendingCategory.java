package com.ainvest.notification.domain.model;

// kinds of variable spending (the fixed monthly payments are in the Finance profile, not here).
// Same list as the CHECK constraint in V1__init.sql
public enum SpendingCategory { FOOD, SHOPPING, TRANSPORT, ENTERTAINMENT, HEALTH, EDUCATION, TRAVEL, OTHER }
