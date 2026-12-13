package com.zerobuild.studio;

public final class AndroidUnitTests {

    private static int passed;

    private static void assertEquals(String name, String expected, String actual) {
        if (!expected.equals(actual)) {
            throw new AssertionError(name + " failed: expected <" + expected + "> but was <" + actual + ">");
        }
        passed++;
        System.out.println("PASS: " + name);
    }

    private static void assertContains(String name, String expectedPart, String actual) {
        if (!actual.contains(expectedPart)) {
            throw new AssertionError(name + " failed: output did not contain <" + expectedPart + ">");
        }
        passed++;
        System.out.println("PASS: " + name);
    }

    private static void assertTrue(String name, boolean actual) {
        if (!actual) {
            throw new AssertionError(name + " failed: expected true");
        }
        passed++;
        System.out.println("PASS: " + name);
    }

    private static void assertFalse(String name, boolean actual) {
        if (actual) {
            throw new AssertionError(name + " failed: expected false");
        }
        passed++;
        System.out.println("PASS: " + name);
    }

    private static void testHtmlEscaping() {
        assertEquals("esc returns empty text for null", "", StorefrontRenderer.esc(null));
        assertEquals(
                "esc encodes HTML special characters",
                "&amp;&lt;&gt;&quot;&#x27;",
                StorefrontRenderer.esc("&<>\"'")
        );
    }

    private static void testBarChartRendering() {
        String chart = StorefrontRenderer.renderBarChartSvg(
                "Sales <Month>",
                new String[]{"Jan"},
                new double[]{25.0},
                new String[]{"#123456"},
                "$"
        );
        assertContains("chart escapes title", "Sales &lt;Month&gt;", chart);
        assertContains("chart includes the category label", "Jan", chart);
        assertContains("chart formats the positive value", "$25", chart);
        assertContains("chart uses the requested bar color", "#123456", chart);

        String zeroChart = StorefrontRenderer.renderBarChartSvg(
                "Zero",
                new String[]{"None"},
                new double[]{0.0},
                new String[]{"#000000"},
                "$"
        );
        assertContains("zero-valued chart renders a visible bar", "height=\"3.0\"", zeroChart);
        assertContains("zero-valued chart displays zero", "$0", zeroChart);
    }

    private static void testLoginPasswordMatching() {
        assertTrue(
                "login accepts a matching password",
                LocalSaasServer.passwordMatches("test-password", "test-password")
        );
        assertFalse(
                "login rejects a wrong password",
                LocalSaasServer.passwordMatches("wrong-password", "test-password")
        );
        assertFalse(
                "login rejects a missing provided password",
                LocalSaasServer.passwordMatches(null, "test-password")
        );
        assertFalse(
                "login rejects a missing stored password",
                LocalSaasServer.passwordMatches("test-password", null)
        );
    }

    public static void main(String[] args) {
        testHtmlEscaping();
        testBarChartRendering();
        testLoginPasswordMatching();
        System.out.println("Ran 12 Android app unit checks: " + passed + " passed, 0 failed.");
    }
}
// python .\android_app\unit_tests\run_tests.py