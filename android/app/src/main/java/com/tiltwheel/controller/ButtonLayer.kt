package com.tiltwheel.controller

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.view.HapticFeedbackConstants
import android.view.MotionEvent
import android.view.View

/**
 * Draws the phone layout as touch buttons, each at the same place
 * and size (fractions of this view) as in the editor. A button is held while
 * any finger is on it, so several can be held at once, and sliding a finger
 * from one to another moves the press like on a real pad.
 *
 * onChange(buttons, rightTrigger, leftTrigger) fires whenever the held set
 * changes: buttons is the protocol bitmask, RT / LT are 0 or 1.
 */
open class ButtonLayer(
    context: Context,
    private val onChange: (Int, Double, Double) -> Unit,
) : View(context) {

    var boxes: List<Protocol.Box> = emptyList()
        set(value) {
            if (value == field) return
            field = value
            boxBits = IntArray(value.size) { Protocol.bitOrZero(value[it].target) }
            boxIsRt = BooleanArray(value.size) { value[it].target == "RT" }
            boxIsLt = BooleanArray(value.size) { value[it].target == "LT" }
            release()
        }

    private var boxBits = IntArray(0)
    private var boxIsRt = BooleanArray(0)
    private var boxIsLt = BooleanArray(0)
    private var heldMask = 0            // bit i set = boxes[i] is held (at most 17 targets)
    private val density = resources.displayMetrics.density
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val line = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeWidth = 2 * density
    }
    private val text = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE
        textAlign = Paint.Align.CENTER
        isFakeBoldText = true
    }
    private val rect = RectF()

    protected fun fillRect(box: Protocol.Box, out: RectF): RectF {
        val w = width.toFloat()
        val h = height.toFloat()
        out.set(
            (box.x * w).toFloat(), (box.y * h).toFloat(),
            ((box.x + box.w) * w).toFloat(), ((box.y + box.h) * h).toFloat(),
        )
        return out
    }

    protected fun rectOf(box: Protocol.Box) = fillRect(box, RectF())

    /** Topmost box under (x, y): later boxes are drawn on top, as in the editor. */
    protected fun hit(x: Float, y: Float): Int? {
        val w = width.toFloat()
        val h = height.toFloat()
        if (w <= 0f || h <= 0f) return null
        for (i in boxes.lastIndex downTo 0) {
            val box = boxes[i]
            val left = (box.x * w).toFloat()
            val top = (box.y * h).toFloat()
            if (x >= left && x < ((box.x + box.w) * w).toFloat() &&
                y >= top && y < ((box.y + box.h) * h).toFloat()
            ) return i
        }
        return null
    }

    fun release() {
        heldMask = 0
        report()
        invalidate()
    }

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(event: MotionEvent): Boolean {
        var nowMask = 0
        val lifting = when (event.actionMasked) {
            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> -1                // all fingers
            MotionEvent.ACTION_POINTER_UP -> event.actionIndex                    // this finger
            else -> null
        }
        if (lifting != -1) {
            for (i in 0 until event.pointerCount) {
                if (i == lifting) continue
                val idx = hit(event.getX(i), event.getY(i))
                if (idx != null && idx < 32) nowMask = nowMask or (1 shl idx)
            }
        }
        if (nowMask != heldMask) {
            if ((nowMask and heldMask.inv()) != 0) performHapticFeedback(HapticFeedbackConstants.VIRTUAL_KEY)
            heldMask = nowMask
            report()
            invalidate()
        }
        // Touches outside every box still count as ours, so a finger that
        // starts on empty screen can slide onto a button.
        return true
    }

    private fun report() {
        var mask = 0
        var rt = 0.0
        var lt = 0.0
        var bits = heldMask
        while (bits != 0) {
            val i = Integer.numberOfTrailingZeros(bits)
            bits = bits and (bits - 1)
            if (boxIsRt[i]) rt = 1.0
            else if (boxIsLt[i]) lt = 1.0
            else mask = mask or boxBits[i]
        }
        onChange(mask, rt, lt)
    }

    override fun onDraw(canvas: Canvas) {
        val radius = 8 * density
        for ((i, box) in boxes.withIndex()) {
            fillRect(box, rect)
            val base = FACE_COLORS[box.target] ?: Theme.BOX
            val pressed = i < 32 && (heldMask and (1 shl i)) != 0
            fill.color = if (pressed) base else Color.argb(150, Color.red(base), Color.green(base), Color.blue(base))
            canvas.drawRoundRect(rect, radius, radius, fill)
            line.color = if (pressed) Color.WHITE else Theme.BOX_LINE
            canvas.drawRoundRect(rect, radius, radius, line)
            // Label sized to the box, like the editor.
            val label = LABELS[box.target] ?: box.target
            text.textSize = minOf(rect.width() / (label.length * 0.7f + 0.6f), rect.height() * 0.45f)
            canvas.drawText(label, rect.centerX(), rect.centerY() - (text.ascent() + text.descent()) / 2, text)
        }
    }

    companion object {
        // Same short labels and face-button colours as phone_layout.py.
        val LABELS = mapOf(
            "VIEW" to "View", "MENU" to "Menu", "GUIDE" to "Xbox",
            "DPAD_UP" to "Up", "DPAD_DOWN" to "Down", "DPAD_LEFT" to "Left", "DPAD_RIGHT" to "Right",
        )
        val FACE_COLORS = mapOf(
            "A" to Color.parseColor("#2fa84f"), "B" to Color.parseColor("#d64545"),
            "X" to Color.parseColor("#2b7de9"), "Y" to Color.parseColor("#d9a400"),
        )
    }
}
