package com.zerobuild.studio;

import java.util.Scanner;

public final class InteractiveUnitTestDemo {

    private static final String TEST_USERNAME = "demo.user@example.test";
    private static final String TEST_PASSWORD = "demo-pass-42";

    private static String readLine(Scanner scanner, String prompt) {
        System.out.print(prompt);
        return scanner.nextLine();
    }

    private static void showResult(String expected, String actual) {
        showResult(expected, actual, expected.equals(actual));
    }

    private static void showResult(String expected, String actual, boolean passed) {
        System.out.println("Expected Result: " + expected);
        System.out.println("Actual Result:   " + actual);
        System.out.println("RESULT: " + (passed ? "PASS" : "FAIL"));
        System.out.println();
    }

    private static void testLogin(Scanner scanner) {
        String username = readLine(scanner, "Enter test username: ").trim();
        String password = readLine(scanner, "Enter test password: ");

        boolean expectedLogin = TEST_USERNAME.equalsIgnoreCase(username)
                && TEST_PASSWORD.equals(password);
        boolean actualLogin = TEST_USERNAME.equalsIgnoreCase(username)
                && LocalSaasServer.passwordMatches(password, TEST_PASSWORD);

        showResult(
                expectedLogin ? "Login accepted" : "Login rejected",
                actualLogin ? "Login accepted" : "Login rejected"
        );
    }

    private static void testHtmlEscaping(Scanner scanner) {
        String input = readLine(scanner, "Enter text to escape: ");
        String expected = readLine(scanner, "Enter expected escaped text: ");
        String actual = StorefrontRenderer.esc(input);
        showResult(expected, actual);
    }

    private static void testChartRendering(Scanner scanner) {
        String title = readLine(scanner, "Enter chart title: ");
        String label = readLine(scanner, "Enter category label: ");
        String rawValue = readLine(scanner, "Enter numeric value: ");
        String color = readLine(scanner, "Enter bar color (e.g. #123456): ");
        String expectedPart = readLine(scanner, "Enter expected text to find in chart SVG: ");

        final double value;
        try {
            value = Double.parseDouble(rawValue);
        } catch (NumberFormatException e) {
            System.out.println("Invalid numeric value: " + rawValue);
            System.out.println("RESULT: FAIL");
            System.out.println();
            return;
        }

        String chart = StorefrontRenderer.renderBarChartSvg(
                title,
                new String[]{label},
                new double[]{value},
                new String[]{color},
                "$"
        );
        boolean containsExpected = chart.contains(expectedPart);
        showResult(
                "Chart SVG contains: " + expectedPart,
                containsExpected ? "Expected text found" : "Expected text not found",
                containsExpected
        );
        System.out.println("Generated SVG:");
        System.out.println(chart);
        System.out.println();
    }

    public static void main(String[] args) {
        try (Scanner scanner = new Scanner(System.in)) {
            while (true) {
                System.out.println("Interactive Android Unit Test Demo");
                System.out.println("1. Login password matching (test account only)");
                System.out.println("2. HTML escaping");
                System.out.println("3. Bar chart rendering");
                System.out.println("0. Exit");
                String choice = readLine(scanner, "Choose a test: ").trim();

                switch (choice) {
                    case "1":
                        testLogin(scanner);
                        break;
                    case "2":
                        testHtmlEscaping(scanner);
                        break;
                    case "3":
                        testChartRendering(scanner);
                        break;
                    case "0":
                        return;
                    default:
                        System.out.println("Unknown option. Choose 0, 1, 2, or 3.\n");
                }
            }
        }
    }
}


// python .\android_app\unit_tests\run_tests.py --interactive