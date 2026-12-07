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
                
                //THE WAY WERE GOING TO SAVE THE FILE OF THE TIMETABLE
                writeGunzip(folder,line  + "_route.json.gz",routeBody, false);
                
                for(String stop : routeStarts(routeBody)){
                    HttpResponse<byte[]> timetable = fetch(client, "/Line/" + line + "/Timetable/" + stop , key);
                    
                    if(timetable.statusCode() == 200){
                        writeGunzip(folder, line + "_" + stop + ".json.gz", (Main.decodeBody(timetable)), false);                        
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

    public static void saveStatus(HttpClient client, String key, String dataDir, Instant now){
        String folder = dataDir + "/status/" + Main.folderFormatter.format(now);
        String fileName = Main.fileFormatter.format(now) + ".jsonl.gz";

        try {
            HttpResponse<byte[]> response = fetch(client, "/Line/Mode/tube/Status", key);
            String body = " ";
            if(response.statusCode() == 200){
                body = Main.decodeBody(response);
            }
            else{
                body = "null";
                Main.logError("Status: HTTP " + response.statusCode());
            }
            
            String line = """
                {"fetched_at":"%s",   "http_status": %d,   "response_body":%s}"""
                .formatted(now,response.statusCode(),body);

            writeGunzip(folder, fileName, line + "\n", true);
        }
        catch(Exception e){
            Main.logError("Status failed: " + e.getClass().getSimpleName());
        }
    }

    public static void writeGunzip(String folder, String fileName, String text, boolean append) throws IOException {
        new File(folder).mkdirs(); //mkdirs makes directory if not exists, w linux. idek if its just linuznbut ye.
        try(Writer writer = 
            new OutputStreamWriter(
            new GZIPOutputStream(
            new FileOutputStream(
                folder + "/" +  fileName, append//THE WAY WERE GOING TO SAVE THE FILE OF THE TIMETABLE
                )),StandardCharsets.UTF_8))
                                
                {
            writer.write(text); 
        }
    }

    public static Set<String> routeStarts(String routeBody) throws IOException{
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
        return starts;
    }
}
