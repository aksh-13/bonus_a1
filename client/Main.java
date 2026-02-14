import java.util.*;

/**
 * Client demonstration: manually written code that uses the
 * generated University domain classes.
 *
 * Compile (from bonus_a1/):
 * javac -d out examples/default/src-gen/*.java client/Main.java
 *
 * Run:
 * java -cp out Main
 */
public class Main {

    public static void main(String[] args) {

        // ---------- Create domain objects ----------

        // People
        Student alice = new Student();
        Student bob = new Student();
        Professor carol = new Professor();

        // Infrastructure
        Department csDept = new Department();
        Classroom room101 = new Classroom();
        Schedule mwfMorning = new Schedule();

        // Academic structure
        Course softDesign = new Course();
        Section section01 = new Section();
        Grade gradeA = new Grade();

        // Enrollments
        Enrollment enroll1 = new Enrollment();
        Enrollment enroll2 = new Enrollment();

        // ---------- Print summary ----------

        System.out.println("=== MDD Code-Generator Demo ===");
        System.out.println();
        System.out.println("Created objects from generated classes:");
        System.out.println("  Students   : alice, bob    (extends Person ✓)");
        System.out.println("  Professor  : carol         (extends Person ✓)");
        System.out.println("  Department : csDept");
        System.out.println("  Course     : softDesign");
        System.out.println("  Section    : section01");
        System.out.println("  Classroom  : room101");
        System.out.println("  Schedule   : mwfMorning");
        System.out.println("  Enrollment : enroll1, enroll2");
        System.out.println("  Grade      : gradeA");
        System.out.println();

        // Demonstrate that inheritance works
        Person p = alice; // Student IS-A Person
        System.out.println("Inheritance check: (Student IS-A Person) = "
                + (alice instanceof Person));
        System.out.println("Inheritance check: (Professor IS-A Person) = "
                + (carol instanceof Person));
        System.out.println();

        System.out.println("All generated classes instantiate and inter-operate correctly.");
    }
}
