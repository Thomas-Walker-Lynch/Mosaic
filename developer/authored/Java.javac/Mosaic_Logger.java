package com.ReasoningTechnology.Mosaic;

/*
  Writes entries to the test log: the output a failing test left on a
  stream, a message about a test, or an error with its stack trace. Each
  entry starts with a line holding the time in ISO 8601, UTC.

  The log is the file Mosaic_log.txt on the scratchpad of the current
  directory, scratchpad/Mosaic_log.txt. When the current directory has no
  scratchpad, the log is Mosaic_log.txt in the current directory. set_file
  names another file. Entries are appended.

  The Python Mosaic writes the same entries, by the same rule, to the same
  file.
*/

import java.io.FileDescriptor;
import java.io.FileOutputStream;
import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintStream;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

public class Mosaic_Logger{

  private static Path file = null;

  // null returns to the default place
  public static void set_file(String path){
    file = path == null ? null : Paths.get(path);
  }

  public static Path get_file(){
    if(file != null) return file;
    if(Files.isDirectory(Paths.get("scratchpad"))) return Paths.get("scratchpad" ,"Mosaic_log.txt");
    return Paths.get("Mosaic_log.txt");
  }

  private static String head(String test_name){
    return
      "\n" + Mosaic_Time.iso_UTC_time()
      + " -----------------------------------------------------------\n"
      + "Test: " + test_name + "\n"
      ;
  }

  // A log that cannot be written must not end the test run, so the failure
  // is reported on the process's original stderr, which a test's
  // redirection does not reach.
  private static void append(String entry){
    Path path = get_file();
    try(FileWriter writer = new FileWriter(path.toFile() ,true)){
      writer.write(entry);
    }catch(IOException e){
      new PrintStream(new FileOutputStream(FileDescriptor.err) ,true)
        .println("Mosaic_Logger:: could not write the log " + path + ": " + e);
    }
  }

  // Formats and logs an output related to a specific test
  public static void output(String test_name ,String stream ,String output_data){
    append(
      head(test_name)
      + "Stream: " + stream + "\n"
      + "Output:\n" + output_data + "\n"
    );
  }

  // Logs a general message for a test
  public static void message(String test_name ,String message){
    append(
      head(test_name)
      + "Message:\n" + message + "\n"
    );
  }

  // Logs a message and the error's stack trace
  public static void error(String test_name ,String message ,Throwable error){
    StringWriter trace = new StringWriter();
    if(error != null) error.printStackTrace(new PrintWriter(trace));
    append(
      head(test_name)
      + "Message:\n" + message + "\n"
      + "Error:\n" + trace
    );
  }

}
