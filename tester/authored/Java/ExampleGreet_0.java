/*
ExampleGreet_0

The skeleton's own test, in Java; tester/authored/Python/ExampleGreet_0.py
is the same test in Python. ExampleGreet is Harmony's example: two
single-file C modules, Math and Greeter, and a program, hello, that uses
them, built by the make build component. When a fresh clone builds,
promotes and passes this test, the skeleton works on this machine: the role
shells and their paths, the build and promote tools, the C tool chain, the
Java tool chain and the Mosaic link. When it fails, the fault is in one of
those, not in the project.

It is also an example of a Mosaic test in Java:

  1. The tests are the methods of the inner class TestSuite, each returning
     Boolean and given one Mosaic_IO. Every method declared in TestSuite is
     taken for a test, so the helpers are methods of the outer class.

  2. The Testbench has pointed System.out and System.err at the capture
     before each test. Java's Mosaic_IO captures at the stream level only, as
     Java has no portable way to move the descriptors beneath the streams, so
     a child process does not write into the capture by itself. The test
     carries hello's output into System.out and System.err, where Mosaic_IO
     captures it, and reads it back with get_out_content() and
     get_err_content(). It then calls clear_buffers(), because the Testbench
     fails a test that leaves output behind.

  3. The output is checked with regular expressions, not compared with a
     fixed string. The test reads the count hello reports and checks that
     the greetings count from 1 up to it, which is what Math and Greeter
     compute. Spacing, or wording around the numbers, can change without
     breaking the test, while a wrong count or a missed greeting is caught.

  4. Each check is a label and a value. A check that fails is named in the
     test log, tester/scratchpad/Mosaic_log.txt, so a failure says which
     check it was.

The test reads what was promoted, consumer/ExampleGreet/, and uses nothing
of the project but its name, so it is the same in every project made from
the skeleton.
*/

import java.io.File;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import com.ReasoningTechnology.Mosaic.Mosaic_IO;
import com.ReasoningTechnology.Mosaic.Mosaic_Logger;
import com.ReasoningTechnology.Mosaic.Mosaic_Quantifier;
import com.ReasoningTechnology.Mosaic.Mosaic_Testbench;

public class ExampleGreet_0{

  // "Calculated base loop count: 3": the count, and nothing else on the line
  static final Pattern PATTERN_COUNT = Pattern.compile("^\\s*Calculated base loop count:\\s*(\\d+)\\s*$" ,Pattern.MULTILINE);
  // "Hello iteration: 2": one greeting, by its number
  static final Pattern PATTERN_GREETING = Pattern.compile("^\\s*Hello iteration:\\s*(\\d+)\\s*$" ,Pattern.MULTILINE);
  // Math.add(1 ,2), as hello.CLI.c computes the count
  static final int COUNT_EXPECTED = 3;

  // ----------------------------------------
  // helpers, outside TestSuite so the Testbench does not take them for tests

  // $REPO_HOME, set by the tester role; test_all runs the tests from tester/
  static File repo_home(){
    String home = System.getenv("REPO_HOME");
    return home != null ? new File(home) : new File(System.getProperty("user.dir")).getAbsoluteFile().getParentFile();
  }

  static File example_dir(){
    return new File(new File(repo_home() ,"consumer") ,"ExampleGreet");
  }

  // the library's name as Harmony.mk makes it: the project's name, '-' as '_'
  static String library_name(){
    String project = System.getenv("PROJECT");
    if(project == null) project = repo_home().getName();
    return "lib" + project.replace('-' ,'_') + ".a";
  }

  // true when every check is true; each that is not is named in the test log
  static Boolean all_logged(String test_name ,String[] label ,Boolean[] check){
    for(int i = 0; i < check.length; ++i){
      if(!Boolean.TRUE.equals(check[i])) Mosaic_Logger.message(test_name ,"check failed: " + label[i]);
    }
    return Mosaic_Quantifier.all(check);
  }

  // ----------------------------------------
  // the tests

  public class TestSuite{

    // promote write put the program, the library and the module sources in consumer/
    public Boolean test_promoted_0(Mosaic_IO io){
      File dir = example_dir();
      File hello = new File(dir ,"hello");
      String[] label = {
        "consumer/ExampleGreet/hello, executable"
        ,"consumer/ExampleGreet/" + library_name()
        ,"consumer/ExampleGreet/Math.lib.c"
        ,"consumer/ExampleGreet/Greeter.lib.c"
      };
      Boolean[] check = {
        hello.isFile() && hello.canExecute()
        ,new File(dir ,library_name()).isFile()
        ,new File(dir ,"Math.lib.c").isFile()
        ,new File(dir ,"Greeter.lib.c").isFile()
      };
      return all_logged("test_promoted_0" ,label ,check);
    }

    // hello runs, and greets as many times as the count it reports
    public Boolean test_hello_0(Mosaic_IO io){
      int status;
      try{
        Process process = new ProcessBuilder(new File(example_dir() ,"hello").getPath())
          .redirectInput(ProcessBuilder.Redirect.from(new File("/dev/null")))
          .start();
        // carry the child's output into the streams Mosaic_IO captures
        String child_out = new String(process.getInputStream().readAllBytes());
        String child_err = new String(process.getErrorStream().readAllBytes());
        System.out.print(child_out);
        System.err.print(child_err);
        if(!process.waitFor(10 ,TimeUnit.SECONDS)){
          process.destroyForcibly();
          Mosaic_Logger.message("test_hello_0" ,"hello did not finish within 10 seconds");
          io.clear_buffers();
          return false;
        }
        status = process.exitValue();
      }catch(Exception e){
        Mosaic_Logger.message("test_hello_0" ,"hello did not run: " + e);
        io.clear_buffers();
        return false;
      }
      String out = io.get_out_content();
      String err = io.get_err_content();
      io.clear_buffers();

      Matcher found = PATTERN_COUNT.matcher(out);
      Integer count = found.find() ? Integer.valueOf(found.group(1)) : null;
      List<Integer> greeting = new ArrayList<>();
      Matcher each = PATTERN_GREETING.matcher(out);
      while(each.find()) greeting.add(Integer.valueOf(each.group(1)));
      List<Integer> expected = new ArrayList<>();
      if(count != null) for(int n = 1; n <= count; ++n) expected.add(n);
      int line_count = 0;
      for(String line : out.split("\n")) if(!line.isBlank()) ++line_count;

      String[] label = {
        "exit status 0"
        ,"nothing on stderr"
        ,"a line giving the count"
        ,"the count is " + COUNT_EXPECTED + ", from Math"
        ,"greetings 1 to the count, from Greeter"
        ,"no other line"
      };
      Boolean[] check = {
        status == 0
        ,err.isEmpty()
        ,count != null
        ,count != null && count == COUNT_EXPECTED
        ,count != null && greeting.equals(expected)
        ,line_count == 1 + greeting.size()
      };
      return all_logged("test_hello_0" ,label ,check);
    }
  }

  public static void main(String[] args){
    TestSuite suite = new ExampleGreet_0().new TestSuite();
    System.exit(Mosaic_Testbench.run(suite));
  }

}
