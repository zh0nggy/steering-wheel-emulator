package com.tiltwheel.controller

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test
import kotlin.math.cos
import kotlin.math.sin

// Tests for tiltAngle(), the math that turns one gravity reading into a
// steering angle. Gravity is about 9.81 m/s^2; x, y, z are the phone's axes
// as Android reports them.
class SteeringSensorTest {
    private val g = 9.81

    /** Gravity reading for a phone held upright and turned `deg` degrees. */
    private fun turned(deg: Double): Triple<Double, Double, Double> {
        val r = Math.toRadians(deg)
        // tiltAngle = -atan2(x, y), so x = -sin, y = cos gives back `deg`.
        return Triple(-g * sin(r), g * cos(r), 0.0)
    }

    private fun angle(t: Triple<Double, Double, Double>) = tiltAngle(t.first, t.second, t.third)

    @Test
    fun uprightPhoneReadsZero() {
        assertEquals(0.0, tiltAngle(0.0, g, 0.0)!!, 1e-9)
    }

    @Test
    fun turningRightIsPositiveAndLeftIsNegative() {
        // The code comment says right turns are positive; check that holds.
        assertEquals(30.0, angle(turned(30.0))!!, 1e-9)
        assertEquals(-30.0, angle(turned(-30.0))!!, 1e-9)
    }

    @Test
    fun angleMatchesTheTurnAllTheWayAround() {
        for (deg in listOf(-179.0, -135.0, -90.0, -45.0, -10.0, 10.0, 45.0, 90.0, 135.0, 179.0)) {
            assertEquals("turned $deg", deg, angle(turned(deg))!!, 1e-9)
        }
    }

    @Test
    fun upsideDownIsTheEdgeOfTheRange() {
        // atan2 can only return -180..180, so a half turn lands on one end.
        // SteeringSensor unwraps past this, so the wheel doesn't jump.
        val a = tiltAngle(0.0, -g, 0.0)!!
        assertEquals(180.0, kotlin.math.abs(a), 1e-9)
    }

    @Test
    fun screenTiltedBackStillGivesTheSameAngle() {
        // Leaning the phone back like a dashboard adds a z component but
        // shouldn't change the wheel angle, only shrink x and y together.
        val (x, y, _) = turned(20.0)
        val lean = 0.6  // fraction of gravity left in the screen plane
        val z = g * kotlin.math.sqrt(1 - lean * lean)
        assertEquals(20.0, tiltAngle(x * lean, y * lean, z)!!, 1e-9)
    }

    @Test
    fun flatPhoneGivesNoAngle() {
        // Lying flat, gravity points straight through the screen.
        assertNull(tiltAngle(0.0, 0.0, g))
        assertNull(tiltAngle(0.0, 0.0, -g))
        // Nearly flat: only a little gravity left in the screen plane.
        assertNull(tiltAngle(0.5, 0.5, g))
    }

    @Test
    fun flatCutoffIsAQuarterOfGravityInTheScreenPlane() {
        // The guard is "in-plane part < 0.25 of total". Just above that the
        // angle comes through, just below it doesn't.
        fun reading(fraction: Double): Double? {
            val inPlane = g * fraction
            val z = g * kotlin.math.sqrt(1 - fraction * fraction)
            return tiltAngle(0.0, inPlane, z)
        }
        assertNotNull(reading(0.26))
        assertNull(reading(0.24))
    }

    @Test
    fun aWeakerReadingGivesTheSameAngle() {
        // The accelerometer fallback can read a bit high or low; only the
        // direction matters, not the size.
        val (x, y, z) = turned(45.0)
        val a = tiltAngle(x * 0.8, y * 0.8, z)!!
        val b = tiltAngle(x * 1.2, y * 1.2, z)!!
        assertEquals(45.0, a, 1e-9)
        assertEquals(45.0, b, 1e-9)
    }
}
