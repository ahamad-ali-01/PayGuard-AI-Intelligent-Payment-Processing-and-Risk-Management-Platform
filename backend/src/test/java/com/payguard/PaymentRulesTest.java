package com.payguard;
import org.junit.jupiter.api.Test;import java.math.BigDecimal;import static org.junit.jupiter.api.Assertions.*;
class PaymentRulesTest {
 @Test void lifecycle(){assertEquals("AUTHORIZED",PaymentRules.next("INITIATED","authorize"));assertEquals("CAPTURED",PaymentRules.next("AUTHORIZED","capture"));assertThrows(IllegalStateException.class,()->PaymentRules.next("INITIATED","capture"));}
 @Test void refunds(){var a=new BigDecimal("100.00");assertEquals("PARTIALLY_REFUNDED",PaymentRules.refund("CAPTURED",a,BigDecimal.ZERO,new BigDecimal("25")));assertEquals("REFUNDED",PaymentRules.refund("PARTIALLY_REFUNDED",a,new BigDecimal("25"),new BigDecimal("75")));assertThrows(IllegalStateException.class,()->PaymentRules.refund("CAPTURED",a,BigDecimal.ZERO,new BigDecimal("101")));}
 @Test void invalidMoney(){assertThrows(IllegalArgumentException.class,()->PaymentRules.money(new BigDecimal("0")));assertThrows(IllegalArgumentException.class,()->PaymentRules.money(new BigDecimal("1.001")));}
}
