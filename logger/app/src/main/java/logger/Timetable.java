package logger;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.OutputStreamWriter;
import java.io.Writer;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import java.util.zip.GZIPOutputStream;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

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

    public static void saveTimetables(HttpClient client, String key, String dataDir, Instant now){
        String folder = dataDir + "/timetables/" + Main.folderFormatter.format(now);
        new File(folder).mkdirs();
        int saved = 0;
        int failed = 0;

        for(String line: LINES){//saving timetabes for EVERY line in underground
            try{
                HttpResponse<byte[]> route = fetch(client, "/Line/" + line + "/Route",key);
                if(route.statusCode() != 200){
                    failed++;
                    Main.logError(line + " route: HTTP " + route.statusCode());
                    continue;//skips everythigg else;
                }
                String routeBody = Main.decodeBody(route);
                try(Writer writer = 
                        new OutputStreamWriter(
                        new GZIPOutputStream(
                        new FileOutputStream(
                            folder + "/" + line + "_route.json.gz", false//THE WAY WERE GOING TO SAVE THE FILE OF THE TIMETABLE
                        )),StandardCharsets.UTF_8))
                        
                        {
                    writer.write(routeBody); 
                }

                JsonNode root = new ObjectMapper().readTree(routeBody);
                if(root.isArray()){ 
                    root = root.path(0);
                }
                Set<String> starts = new TreeSet<>();

                for(JsonNode sec : root.path("routeSections")){
                    String origin = sec.path("originator").asText("");
                    if(!origin.isEmpty()){
                        starts.add(origin);
                    }
                }

                for(String stop : starts){
                    HttpResponse<byte[]> timetable = fetch(client, "/Line/" + line + "/Timetable/" + stop , key);
                    
                    if(timetable.statusCode() == 200){
                        try(Writer writer = 
                                new OutputStreamWriter(
                                new GZIPOutputStream(
                                new FileOutputStream(
                                    folder + "/" + line + "_" + stop + ".json.gz", false//THE WAY WERE GOING TO SAVE THE FILE OF THE TIMETABLE
                                )),StandardCharsets.UTF_8))
                                
                                {
                            writer.write(Main.decodeBody(timetable)); 
                        }
                        saved++;
                    }

                    else{
                        failed++;
                        Main.logError(line + " timetable from " + stop + ": HTTP " + timetable.statusCode());
                    }
                }


            }
            catch(Exception e){
                failed++;
                Main.logError(line + " timetables failed: " + e.getClass().getSimpleName());
            }
            

        }    
        Main.log("Timetables: " + saved + " saved, " + failed + " failed");
    }
}
