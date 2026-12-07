package com.payguard;
import java.nio.charset.StandardCharsets;
import javax.crypto.spec.SecretKeySpec;
import com.nimbusds.jose.jwk.source.ImmutableSecret;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.*;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.security.web.SecurityFilterChain;
@Configuration public class SecurityConfig {
 @Bean BCryptPasswordEncoder passwords(){return new BCryptPasswordEncoder();}
 @Bean SecretKeySpec key(@Value("${payguard.jwt}") String secret){byte[] b=secret.getBytes(StandardCharsets.UTF_8);if(b.length<32)throw new IllegalArgumentException("JWT_SECRET needs >=32 bytes");return new SecretKeySpec(b,"HmacSHA256");}
 @Bean JwtEncoder encoder(SecretKeySpec k){return new NimbusJwtEncoder(new ImmutableSecret<>(k));}
 @Bean JwtDecoder decoder(SecretKeySpec k){var d=NimbusJwtDecoder.withSecretKey(k).build();d.setJwtValidator(JwtValidators.createDefaultWithIssuer("payguard"));return d;}
 @Bean SecurityFilterChain chain(HttpSecurity h)throws Exception{return h.csrf(c->c.disable()).sessionManagement(s->s.sessionCreationPolicy(SessionCreationPolicy.STATELESS)).authorizeHttpRequests(a->a.requestMatchers("/api/auth/**","/actuator/health","/v3/api-docs/**","/swagger-ui/**","/swagger-ui.html").permitAll().requestMatchers("/api/admin/**","/actuator/metrics/**").hasAuthority("SCOPE_ADMIN").anyRequest().authenticated()).oauth2ResourceServer(o->o.jwt(j->{})).build();}
}
