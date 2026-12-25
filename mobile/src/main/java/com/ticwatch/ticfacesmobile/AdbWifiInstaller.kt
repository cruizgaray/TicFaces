package com.ticwatch.ticfacesmobile

import android.content.Context
import dadb.AdbKeyPair
import dadb.Dadb
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
import java.net.ConnectException
import java.net.InetSocketAddress
import java.net.Socket
import java.net.SocketTimeoutException
import java.net.UnknownHostException

data class AdbConfig(
    val host: String = "",
    val port: Int = 5555,
) {
    val isConfigured: Boolean get() = host.isNotBlank() && port in 1..65535
    val display: String get() = if (isConfigured) "$host:$port" else ""
}

sealed class AdbResult {
    data class Success(val message: String) : AdbResult()
    data class Error(val message: String) : AdbResult()
}

object AdbWifiInstaller {
    private const val PREFS_NAME = "ticfaces_adb_prefs"
    private const val KEY_HOST = "adb_host"
    private const val KEY_PORT = "adb_port"
    private const val CONNECT_TIMEOUT_MS = 5_000

    fun loadConfig(context: Context): AdbConfig {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        val host = prefs.getString(KEY_HOST, "")?.trim().orEmpty()
        val port = prefs.getInt(KEY_PORT, 5555).takeIf { it in 1..65535 } ?: 5555
        return AdbConfig(host, port)
    }

    fun saveConfig(context: Context, host: String, port: Int) {
        val prefs = context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
        prefs.edit()
            .putString(KEY_HOST, host.trim())
            .putInt(KEY_PORT, port.coerceIn(1, 65535))
            .apply()
    }

    fun clearConfig(context: Context) {
        context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
            .edit()
            .remove(KEY_HOST)
            .remove(KEY_PORT)
            .apply()
    }

    private fun getOrCreateKeyPair(context: Context): AdbKeyPair {
        val keyDir = File(context.filesDir, "adb").apply { mkdirs() }
        val privateKey = File(keyDir, "adbkey")
        val publicKey = File(keyDir, "adbkey.pub")
        if (!privateKey.exists() || !publicKey.exists()) {
            AdbKeyPair.generate(privateKey, publicKey)
        }
        return AdbKeyPair.read(privateKey, publicKey)
    }

    private fun checkTcpReachable(host: String, port: Int) {
        Socket().use { socket ->
            socket.connect(InetSocketAddress(host, port), CONNECT_TIMEOUT_MS)
        }
    }

    suspend fun testConnection(context: Context, host: String, port: Int): AdbResult =
        withContext(Dispatchers.IO) {
            try {
                val cleanHost = host.trim()
                if (cleanHost.isEmpty() || port !in 1..65535) {
                    return@withContext AdbResult.Error(context.getString(R.string.adb_err_invalid))
                }
                checkTcpReachable(cleanHost, port)
                val keyPair = getOrCreateKeyPair(context)
                Dadb.create(cleanHost, port, keyPair).use { dadb ->
                    val model = dadb.shell("getprop ro.product.model").output.trim()
                    val release = dadb.shell("getprop ro.build.version.release").output.trim()
                    val label = listOf(model, if (release.isNotEmpty()) "Android $release" else "")
                        .filter { it.isNotEmpty() }
                        .joinToString(" · ")
                        .ifEmpty { "$cleanHost:$port" }
                    AdbResult.Success(context.getString(R.string.adb_connected_ok, label))
                }
            } catch (e: Exception) {
                AdbResult.Error(friendlyError(context, e))
            }
        }

    suspend fun installApk(
        context: Context,
        host: String,
        port: Int,
        apkFile: File,
    ): AdbResult = withContext(Dispatchers.IO) {
        try {
            val cleanHost = host.trim()
            if (cleanHost.isEmpty() || port !in 1..65535) {
                return@withContext AdbResult.Error(context.getString(R.string.adb_err_invalid))
            }
            checkTcpReachable(cleanHost, port)
            val keyPair = getOrCreateKeyPair(context)
            Dadb.create(cleanHost, port, keyPair).use { dadb ->
                dadb.install(apkFile)
            }
            AdbResult.Success(context.getString(R.string.adb_install_ok))
        } catch (e: Exception) {
            AdbResult.Error(friendlyError(context, e))
        }
    }

    private fun friendlyError(context: Context, e: Exception): String {
        val raw = e.message.orEmpty()
        return when {
            e is UnknownHostException -> context.getString(R.string.adb_err_unreachable)
            e is SocketTimeoutException -> context.getString(R.string.adb_err_timeout)
            e is ConnectException -> context.getString(R.string.adb_err_refused)
            raw.contains("STLS", ignoreCase = true) ||
                raw.contains("TLS", ignoreCase = true) ||
                raw.contains("unexpected message", ignoreCase = true) ->
                context.getString(R.string.adb_err_tls)
            raw.isNotBlank() -> context.getString(R.string.adb_err_generic, raw)
            else -> context.getString(R.string.adb_err_generic, e.javaClass.simpleName)
        }
    }
}
