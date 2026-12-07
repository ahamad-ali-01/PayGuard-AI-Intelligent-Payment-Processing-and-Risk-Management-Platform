package com.payguard;
import java.math.BigDecimal;
import java.util.Set;
public final class PaymentRules {
 private PaymentRules(){}
 public static BigDecimal money(BigDecimal a){if(a==null||a.signum()<=0||a.scale()>2||a.compareTo(new BigDecimal("9999999999999999.99"))>0)throw new IllegalArgumentException("Invalid amount");return a.setScale(2);}
 public static String next(String state,String action){return switch(action){case "authorize" -> require(state,Set.of("INITIATED"),"AUTHORIZED");case "fail" -> require(state,Set.of("INITIATED","AUTHORIZED"),"FAILED");case "capture" -> require(state,Set.of("AUTHORIZED"),"CAPTURED");case "cancel" -> require(state,Set.of("INITIATED","AUTHORIZED"),"CANCELLED");default -> throw new IllegalArgumentException("Unknown action");};}
 private static String require(String s,Set<String> allowed,String next){if(!allowed.contains(s))throw new IllegalStateException("Invalid payment transition");return next;}
 public static String refund(String state,BigDecimal amount,BigDecimal already,BigDecimal requested){money(requested);if(!Set.of("CAPTURED","PARTIALLY_REFUNDED").contains(state)||already.add(requested).compareTo(amount)>0)throw new IllegalStateException("Refund not allowed");return already.add(requested).compareTo(amount)==0?"REFUNDED":"PARTIALLY_REFUNDED";}
}
