package com.tiltwheel.controller

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

// Tests for the small helpers in Filters.kt. SteeringAcceleration has its own
// file (SteeringAccelerationTest.kt), so it isn't repeated here.
class FiltersTest {

    // wrapDegrees: any angle -> the same direction, written between -180 and 180.

    @Test
    fun wrapDegreesLeavesNormalAnglesAlone() {
        assertEquals(0.0, wrapDegrees(0.0), 1e-9)
        assertEquals(45.0, wrapDegrees(45.0), 1e-9)
        assertEquals(-90.0, wrapDegrees(-90.0), 1e-9)
    }

    @Test
    fun wrapDegreesFoldsBigAnglesBackIntoRange() {
        assertEquals(-170.0, wrapDegrees(190.0), 1e-9)   // 190 right = 170 left
        assertEquals(170.0, wrapDegrees(-190.0), 1e-9)
        assertEquals(10.0, wrapDegrees(370.0), 1e-9)     // a full turn plus 10
        assertEquals(-10.0, wrapDegrees(-730.0), 1e-9)   // two full turns the other way
    }

    @Test
    fun wrapDegreesPicksMinus180ForTheHalfTurn() {
        // 180 and -180 point the same way; the formula always returns -180.
        assertEquals(-180.0, wrapDegrees(180.0), 1e-9)
        assertEquals(-180.0, wrapDegrees(-180.0), 1e-9)
    }

    // Ramp: turns a button (0 or 1) into a pedal that moves smoothly.

    @Test
    fun rampRisesAtTheSetSpeedAndStopsAtOne() {
        val ramp = Ramp(riseSeconds = 0.4, fallSeconds = 0.2)
        assertEquals(0.25, ramp.update(1.0, 0.1), 1e-9)   // 0.1 s of a 0.4 s rise
        assertEquals(0.5, ramp.update(1.0, 0.1), 1e-9)
        assertEquals(1.0, ramp.update(1.0, 1.0), 1e-9)    // never overshoots
    }

    @Test
    fun rampFallsFasterThanItRises() {
        val ramp = Ramp(riseSeconds = 0.4, fallSeconds = 0.2)
        ramp.update(1.0, 1.0)                              // fully pressed
        assertEquals(0.5, ramp.update(0.0, 0.1), 1e-9)    // 0.1 s of a 0.2 s fall
        assertEquals(0.0, ramp.update(0.0, 1.0), 1e-9)    // never goes below zero
    }

    @Test
    fun rampResetDropsStraightToZero() {
        val ramp = Ramp()
        ramp.update(1.0, 1.0)
        ramp.reset()
        assertEquals(0.0, ramp.value, 1e-9)
    }

    // OneEuroFilter: smooths the steering angle. More smoothing when still,
    // less when turning fast.

    @Test
    fun filterPassesTheFirstSampleStraightThrough() {
        val filter = OneEuroFilter()
        assertEquals(30.0, filter.update(30.0, 0.005), 1e-9)
    }

    @Test
    fun filterIgnoresSamplesWithNoTimeStep() {
        // dt = 0 would divide by zero, so the filter just jumps to the value.
        val filter = OneEuroFilter()
        filter.update(0.0, 0.005)
        assertEquals(50.0, filter.update(50.0, 0.0), 1e-9)
    }

    @Test
    fun filterMovesPartWayTowardsAJump() {
        val filter = OneEuroFilter()
        filter.update(0.0, 0.005)
        val next = filter.update(10.0, 0.005)
        assertTrue("should move towards 10, got $next", next > 0.0 && next < 10.0)
    }

    @Test
    fun filterSettlesOnAValueThatStopsChanging() {
        val filter = OneEuroFilter()
        filter.update(0.0, 0.005)
        var out = 0.0
        repeat(2000) { out = filter.update(20.0, 0.005) }  // 10 seconds at 200 Hz
        assertEquals(20.0, out, 0.01)
    }

    @Test
    fun filterFollowsFastTurnsCloserThanSlowOnes() {
        // The point of the filter: a quick turn should lag less than a
        // slow drift, measured as a fraction of how far the input moved.
        val slow = OneEuroFilter()
        val fast = OneEuroFilter()
        slow.update(0.0, 0.005)
        fast.update(0.0, 0.005)
        var slowOut = 0.0
        var fastOut = 0.0
        for (i in 1..20) {
            slowOut = slow.update(i * 0.05, 0.005)   // 10 deg/s
            fastOut = fast.update(i * 2.0, 0.005)    // 400 deg/s
        }
        val slowLag = (1.0 - slowOut) / 1.0
        val fastLag = (40.0 - fastOut) / 40.0
        assertTrue("fast lag $fastLag should be under slow lag $slowLag", fastLag < slowLag)
    }

    @Test
    fun filterResetForgetsTheOldValue() {
        val filter = OneEuroFilter()
        filter.update(90.0, 0.005)
        filter.reset()
        assertNull(filter.value)
        assertEquals(-5.0, filter.update(-5.0, 0.005), 1e-9)
    }

    // RollingStats: average and max of the last second, used for ping.

    @Test
    fun rollingStatsAveragesAndFindsTheMax() {
        val stats = RollingStats(window = 1.0)
        stats.add(10.0, now = 100.0)
        stats.add(20.0, now = 100.2)
        stats.add(30.0, now = 100.4)
        val (avg, max) = stats.summary(now = 100.5)!!
        assertEquals(20.0, avg, 1e-9)
        assertEquals(30.0, max, 1e-9)
    }

    @Test
    fun rollingStatsDropsSamplesOlderThanTheWindow() {
        val stats = RollingStats(window = 1.0)
        stats.add(100.0, now = 10.0)
        stats.add(5.0, now = 10.8)
        // At 11.5 the first sample is 1.5 s old and should be gone.
        assertEquals(1, stats.count(now = 11.5))
        assertEquals(5.0, stats.summary(now = 11.5)!!.second, 1e-9)
    }

    @Test
    fun rollingStatsIsEmptyWithNoRecentSamples() {
        val stats = RollingStats(window = 1.0)
        assertNull(stats.summary(now = 0.0))
        stats.add(1.0, now = 0.0)
        assertNull(stats.summary(now = 5.0))
    }
}
