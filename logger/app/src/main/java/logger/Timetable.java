package logger;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.List;

public class Timetable {//LAST MINUTE ADDITION i completely forgot about this until ai brought it up again RIGHT AFTER I MOVE THE DATES TO 5TH DECEMBER 00:00UTC kmt.
    private static final String BASE = "https://api.tfl.gov.uk";
    private static final List<String> LINES = List.of("bakerloo", "central", "circle", "district", "hammersmith-city", "jubilee", "metropolitan", "northern", "piccadilly", "victoria", "waterloo-city");
    
   public static HttpResponse<byte[]> fetch(HttpClient client, String path, String key)throws IOException, InterruptedException {
        HttpRequest req = HttpRequest.newBuilder(URI.create(BASE + path + "?app_key=" + key))
            .header("Accept-Encoding", "gzip")
            .timeout(Duration.ofSeconds(30))
            .build();

        return client.send(req, HttpResponse.BodyHandlers.ofByteArray());
   }
}
