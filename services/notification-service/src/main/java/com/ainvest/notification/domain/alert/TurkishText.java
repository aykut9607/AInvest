package com.ainvest.notification.domain.alert;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.text.DecimalFormat;
import java.text.DecimalFormatSymbols;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;
import java.util.Locale;

// number, date and "when" wording for the Turkish messages. The sentences are written so that no suffix is
// glued to a number ("15.000 TL tutarında", "9 Aralık tarihinde"), which avoids wrong vowel harmony
final class TurkishText {

    private static final Locale TR = Locale.of("tr", "TR");
    private static final DateTimeFormatter DAY_MONTH = DateTimeFormatter.ofPattern("d MMMM", TR);
    private static final DateTimeFormatter DAY_MONTH_YEAR = DateTimeFormatter.ofPattern("d MMMM yyyy", TR);

    private TurkishText() {
    }

    //example lets say 15234.56 -> "15.235 TL" (whole liras, dot as the thousands separator)
    static String money(BigDecimal amount) {
        DecimalFormat format = new DecimalFormat("#,##0", DecimalFormatSymbols.getInstance(TR));
        return format.format(amount.setScale(0, RoundingMode.HALF_UP)) + " TL";
    }

    // "9 Aralık", with the year only when it is not this year
    static String date(LocalDate date, LocalDate today) {
        return (date.getYear() == today.getYear() ? DAY_MONTH : DAY_MONTH_YEAR).format(date);
    }

    // "bugün", "yarın", "12 gün sonra", "yaklaşık 3 ay sonra"
    static String when(LocalDate date, LocalDate today) {
        long days = ChronoUnit.DAYS.between(today, date);
        if (days <= 0) {
            return "bugün";
        }
        if (days == 1) {
            return "yarın";
        }
        if (days <= 31) {
            return days + " gün sonra";
        }
        long months = Math.max(1, Math.round(days / 30.44));
        return "yaklaşık " + months + " ay sonra";
    }
}
