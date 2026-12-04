package logger;

import org.junit.jupiter.api.Assertions.*;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;

public class MainTest {
    private Prediction at(String line, String timestamp){
        return new Prediction(
            "201", 
            line, 
            "940GZZLUVIC", 
            "Victoria Underground Station", 
            null, 
            "inbound",
            null, 
            null, 
            "Brixton", 
            "At Victoria", 
            "2026-12-04T12:05:00Z", 
            timestamp, 
            60);
    }

    @Test 
    void rawSkippedJustUnder3GB(){
        assertFalse(Main.shouldWriteRaw(2_900_000_000L));
    }

    @Test
    void rawWrittenAbove3GB(){
        assertTrue(Main.shouldWriteRaw(10_000_000_000L));
    }

    @Test 
    void rawWrittenEdge(){
        assertTrue(Main.shouldWriteRaw(Long.MAX_VALUE));
    }

    @Test
    void emptyList(){
        assertNull(Main.newestTimestamp(List.of())); 
    }

    @Test
    void rawWrittenExactlyAt3GB(){
        assertTrue(Main.shouldWriteRaw(3L * 1024 * 1024 * 1024));
    }

    @Test
    void rawSkippedOneByteUnder3GB(){
        assertFalse(Main.shouldWriteRaw(3L * 1024 * 1024 * 1024 - 1));
    }

    @Test
    void newestPicksLaterTimeNotLongerText(){
        // as text "24.3Z" > "24.32658Z" (Z sorts after 2), but in time 24.3 s is EARLIER
        List<Prediction> ps = List.of(at("victoria", "2026-12-04T12:00:24.3Z"),
                                      at("victoria", "2026-12-04T12:00:24.32658Z"));
        assertEquals("2026-12-04T12:00:24.32658Z", Main.newestTimestamp(ps));
    }

}
