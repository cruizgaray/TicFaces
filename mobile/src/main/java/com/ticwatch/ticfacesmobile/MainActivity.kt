package com.ticwatch.ticfacesmobile

import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.provider.MediaStore
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.GridItemSpan
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.CheckCircle
import androidx.compose.material.icons.rounded.Download
import androidx.compose.material.icons.rounded.Info
import androidx.compose.material.icons.rounded.Refresh
import androidx.compose.material.icons.rounded.Share
import androidx.compose.material.icons.rounded.Watch
import androidx.compose.material.icons.rounded.Wifi
import androidx.compose.material.icons.rounded.WifiOff
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilledTonalIconButton
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.IconButtonDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.FileProvider
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.BufferedReader
import java.io.File
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL

data class MobileFaceItem(
    val id: String,
    val packageName: String,
    val name: String,
    val subtitle: String,
    val apkUrl: String,
    val previewUrl: String = "",
)

private const val REPO_BASE = "https://github.com/cruizgaray/TicFaces/releases/download/v1.1.0"
private const val RAW_REPO_BASE = "https://raw.githubusercontent.com/cruizgaray/TicFaces/main"
private const val CATALOG_URL = "$RAW_REPO_BASE/catalog.json"
private const val MANAGER_APK_URL = "$REPO_BASE/manager-release.apk"

private val DEFAULT_FACES = listOf(
    MobileFaceItem("ticbig", "com.ticwatch.ticbig", "TicBig", "Editorial +50% · 6 colors", "$REPO_BASE/ticbig-release.apk"),
    MobileFaceItem("ticstack", "com.ticwatch.ticstack", "TicStack", "AMOLED stacked · Sandstone", "$REPO_BASE/ticstack-release.apk"),
    MobileFaceItem("ticmachu", "com.ticwatch.ticmachu", "TicMachu", "Machu Picchu · 5 colors", "$REPO_BASE/ticmachu-release.apk"),
    MobileFaceItem("ticatlas", "com.ticwatch.ticatlas", "TicAtlas", "Topographic · Wallet slot", "$REPO_BASE/ticatlas-release.apk"),
    MobileFaceItem("ticchrono", "com.ticwatch.ticchrono", "TicChrono", "Bauhaus analog · 6 colors", "$REPO_BASE/ticchrono-release.apk"),
    MobileFaceItem("ticorbit", "com.ticwatch.ticorbit", "TicOrbit", "Live orbital rings · AMOLED", "$REPO_BASE/ticorbit-release.apk"),
    MobileFaceItem("ticroyal", "com.ticwatch.ticroyal", "TicRoyal", "Gold & obsidian · 3 sub-dials", "$REPO_BASE/ticroyal-release.apk"),
    MobileFaceItem("ticsplit", "com.ticwatch.ticsplit", "TicSplit", "Split panel · Orange/Bronze", "$REPO_BASE/ticsplit-release.apk"),
    MobileFaceItem("ticultra", "com.ticwatch.ticultra", "TicUltra", "Tactical hybrid · Orange", "$REPO_BASE/ticultra-release.apk"),
    MobileFaceItem("ticclassic", "com.ticwatch.ticclassic", "TicClassic", "Sunburst · 8 pastel colors", "$REPO_BASE/ticclassic-release.apk"),
    MobileFaceItem("ticmahogany", "com.ticwatch.ticmahogany", "TicMahogany", "Warm mahogany · 6 colors · 5 comp.", "$REPO_BASE/ticmahogany-release.apk"),
    MobileFaceItem("ticfield", "com.ticwatch.ticfield", "TicField", "Tactical analog · 3 subdials · 6 colors", "$REPO_BASE/ticfield-release.apk"),
    MobileFaceItem("ticstreet", "com.ticwatch.ticstreet", "TicStreet", "Industrial cream · Steps/Battery arcs", "$REPO_BASE/ticstreet-release.apk"),
    MobileFaceItem("ticdune", "com.ticwatch.ticdune", "TicDune", "Sandstone desert · Pastel giant time", "$REPO_BASE/ticdune-release.apk"),
    MobileFaceItem("ticmisti", "com.ticwatch.ticmisti", "TicMisti", "El Misti Arequipa · XL stacked · 6 colors", "$REPO_BASE/ticmisti-release.apk"),
    MobileFaceItem("tictrail", "com.ticwatch.tictrail", "TicTrail", "Outdoor dashboard · Wallet · 8 pastel colors", "$REPO_BASE/tictrail-release.apk"),
    MobileFaceItem("ticdual", "com.ticwatch.ticdual", "TicDual", "Split hybrid B/W · Orange pillar · 4 comp.", "$REPO_BASE/ticdual-release.apk"),
    MobileFaceItem("ticpop", "com.ticwatch.ticpop", "TicPop", "Pop-Art CMY · Striped XL · Orbit ring", "$REPO_BASE/ticpop-release.apk"),
    MobileFaceItem("ticforge", "com.ticwatch.ticforge", "TicForge", "3D machined graphite · Rotating neon", "$REPO_BASE/ticforge-release.apk"),
    MobileFaceItem("ticendless", "com.ticwatch.ticendless", "TicEndless", "Time never stops · Live tourbillon", "$REPO_BASE/ticendless-release.apk"),
    MobileFaceItem("ticprism", "com.ticwatch.ticprism", "TicPrism", "Extra-large 2x2 · Rainbow ring", "$REPO_BASE/ticprism-release.apk"),
    MobileFaceItem("ticbig2", "com.ticwatch.ticbig2", "TicBig2", "Ultra-tall editorial · 6 themes", "$REPO_BASE/ticbig2-release.apk"),
    MobileFaceItem("ticbold", "com.ticwatch.ticbold", "TicBold", "Chunky tilted HH/MM · 7 colors", "$REPO_BASE/ticbold-release.apk"),
    MobileFaceItem("ticdisc", "com.ticwatch.ticdisc", "TicDisc", "Minimal concentric · Pill hour", "$REPO_BASE/ticdisc-release.apk"),
    MobileFaceItem("ticapex", "com.ticwatch.ticapex", "TicApex", "Tactical bronze · 6 comp. · SEC ring", "$REPO_BASE/ticapex-release.apk"),
)

private val TicFacesColors = darkColorScheme(
    primary = Color(0xFFD6C0A2),
    onPrimary = Color(0xFF1F1914),
    secondary = Color(0xFF34D399),
    background = Color(0xFF0A0C10),
    surface = Color(0xFF151921),
    onBackground = Color(0xFFF3F4F6),
    onSurface = Color(0xFFF3F4F6),
    onSurfaceVariant = Color(0xFF9AA0A6),
)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme(colorScheme = TicFacesColors) {
                TicFacesMobileApp()
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun TicFacesMobileApp() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()

    var faces by remember { mutableStateOf(DEFAULT_FACES) }
    var isRefreshing by remember { mutableStateOf(false) }
    var busyId by remember { mutableStateOf<String?>(null) }
    var busyLabel by remember { mutableStateOf<String?>(null) }
    var showGuide by remember { mutableStateOf(false) }
    var showAdbDialog by remember { mutableStateOf(false) }
    var adbConfig by remember { mutableStateOf(AdbWifiInstaller.loadConfig(context)) }

    val localStatus = stringResource(R.string.status_local, faces.size)
    val offlineStatus = stringResource(R.string.status_offline)
    var statusText by remember { mutableStateOf(localStatus) }
    val downloadErr = stringResource(R.string.download_error)
    val chooserTitle = stringResource(R.string.share_chooser_title)
    val downloadingText = stringResource(R.string.btn_downloading)
    val installingText = stringResource(R.string.btn_installing)

    val triggerRefresh: () -> Unit = {
        scope.launch {
            isRefreshing = true
            val remote = fetchCatalog()
            if (remote != null && remote.isNotEmpty()) {
                faces = remote
                statusText = context.getString(R.string.status_remote, remote.size)
            } else {
                statusText = offlineStatus
            }
            isRefreshing = false
        }
    }

    val downloadAndShare: (String, String, String) -> Unit = { id, fileName, url ->
        scope.launch {
            busyId = id
            busyLabel = downloadingText
            val file = downloadApkToCache(context, fileName, url)
            busyId = null
            busyLabel = null
            if (file != null) {
                val saved = saveApkToDownloads(context, fileName, file)
                if (saved) {
                    Toast.makeText(
                        context,
                        context.getString(R.string.saved_to_downloads, fileName),
                        Toast.LENGTH_LONG,
                    ).show()
                }
                shareApk(context, file, chooserTitle)
            } else {
                Toast.makeText(context, downloadErr, Toast.LENGTH_LONG).show()
            }
        }
    }

    val downloadAndInstallAdb: (String, String, String) -> Unit = { id, fileName, url ->
        if (!adbConfig.isConfigured) {
            showAdbDialog = true
        } else {
            scope.launch {
                busyId = id
                busyLabel = downloadingText
                val file = downloadApkToCache(context, fileName, url)
                if (file == null) {
                    busyId = null
                    busyLabel = null
                    Toast.makeText(context, downloadErr, Toast.LENGTH_LONG).show()
                    return@launch
                }
                busyLabel = installingText
                val result = AdbWifiInstaller.installApk(context, adbConfig.host, adbConfig.port, file)
                busyId = null
                busyLabel = null
                when (result) {
                    is AdbResult.Success -> {
                        Toast.makeText(context, result.message, Toast.LENGTH_SHORT).show()
                    }
                    is AdbResult.Error -> {
                        Toast.makeText(context, result.message, Toast.LENGTH_LONG).show()
                    }
                }
            }
        }
    }

    Scaffold(
        containerColor = MaterialTheme.colorScheme.background,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.background,
                ),
                title = {
                    Column {
                        Text(
                            text = stringResource(R.string.app_name),
                            fontWeight = FontWeight.Bold,
                            fontSize = 20.sp,
                            color = MaterialTheme.colorScheme.primary,
                        )
                        Text(
                            text = statusText,
                            fontSize = 12.sp,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                },
                actions = {
                    IconButton(onClick = { showAdbDialog = true }) {
                        Icon(
                            imageVector = if (adbConfig.isConfigured) Icons.Rounded.Wifi else Icons.Rounded.WifiOff,
                            contentDescription = stringResource(R.string.adb_title),
                            tint = if (adbConfig.isConfigured) Color(0xFF34D399) else MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    IconButton(onClick = { showGuide = true }) {
                        Icon(
                            imageVector = Icons.Rounded.Info,
                            contentDescription = stringResource(R.string.btn_guide),
                            tint = MaterialTheme.colorScheme.primary,
                        )
                    }
                    IconButton(onClick = { if (!isRefreshing) triggerRefresh() }) {
                        if (isRefreshing) {
                            CircularProgressIndicator(
                                modifier = Modifier.size(20.dp),
                                strokeWidth = 2.dp,
                                color = MaterialTheme.colorScheme.primary,
                            )
                        } else {
                            Icon(
                                imageVector = Icons.Rounded.Refresh,
                                contentDescription = stringResource(R.string.btn_refresh),
                                tint = MaterialTheme.colorScheme.primary,
                            )
                        }
                    }
                },
            )
        },
    ) { padding ->
        LazyVerticalGrid(
            columns = GridCells.Fixed(2),
            modifier = Modifier
                .fillMaxSize()
                .padding(padding),
            contentPadding = PaddingValues(14.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
            horizontalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            item(span = { GridItemSpan(2) }) {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    Card(
                        colors = CardDefaults.cardColors(
                            containerColor = if (adbConfig.isConfigured) Color(0xFF132620) else MaterialTheme.colorScheme.surface,
                        ),
                        shape = RoundedCornerShape(14.dp),
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable { showAdbDialog = true },
                    ) {
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(horizontal = 14.dp, vertical = 10.dp),
                            verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp),
                        ) {
                            Icon(
                                imageVector = if (adbConfig.isConfigured) Icons.Rounded.CheckCircle else Icons.Rounded.Wifi,
                                contentDescription = null,
                                tint = if (adbConfig.isConfigured) Color(0xFF34D399) else MaterialTheme.colorScheme.primary,
                                modifier = Modifier.size(18.dp),
                            )
                            Text(
                                text = if (adbConfig.isConfigured) {
                                    stringResource(R.string.adb_banner_set, adbConfig.display)
                                } else {
                                    stringResource(R.string.adb_banner_unset)
                                },
                                color = if (adbConfig.isConfigured) Color(0xFF6EE7B7) else MaterialTheme.colorScheme.onSurface,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Medium,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis,
                            )
                        }
                    }

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(10.dp),
                    ) {
                        OutlinedButton(
                            onClick = { showGuide = true },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(14.dp),
                        ) {
                            Icon(Icons.Rounded.Info, contentDescription = null, modifier = Modifier.size(16.dp))
                            Spacer(Modifier.width(6.dp))
                            Text(stringResource(R.string.btn_guide), maxLines = 1, fontSize = 12.sp)
                        }
                        Button(
                            onClick = {
                                if (busyId == null) {
                                    if (adbConfig.isConfigured) {
                                        downloadAndInstallAdb("manager", "TicFaces-WatchManager.apk", MANAGER_APK_URL)
                                    } else {
                                        downloadAndShare("manager", "TicFaces-WatchManager.apk", MANAGER_APK_URL)
                                    }
                                }
                            },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(14.dp),
                            colors = ButtonDefaults.buttonColors(
                                containerColor = Color(0xFF1F3B31),
                                contentColor = Color(0xFF6EE7B7),
                            ),
                        ) {
                            if (busyId == "manager") {
                                CircularProgressIndicator(
                                    modifier = Modifier.size(14.dp),
                                    strokeWidth = 2.dp,
                                    color = Color(0xFF6EE7B7),
                                )
                            } else {
                                Icon(Icons.Rounded.Watch, contentDescription = null, modifier = Modifier.size(16.dp))
                            }
                            Spacer(Modifier.width(6.dp))
                            Text(
                                text = if (busyId == "manager") busyLabel.orEmpty() else stringResource(R.string.btn_watch_manager),
                                maxLines = 1,
                                fontSize = 12.sp,
                            )
                        }
                    }
                }
            }

            items(items = faces, key = { it.id }) { face ->
                FaceGalleryCard(
                    item = face,
                    adbEnabled = adbConfig.isConfigured,
                    isBusy = busyId == face.id,
                    busyText = busyLabel,
                    onInstallClick = {
                        if (busyId == null) {
                            downloadAndInstallAdb(face.id, "${face.id}-release.apk", face.apkUrl)
                        }
                    },
                    onSendClick = {
                        if (busyId == null) {
                            downloadAndShare(face.id, "${face.id}-release.apk", face.apkUrl)
                        }
                    },
                )
            }
        }
    }

    if (showAdbDialog) {
        AdbWifiDialog(
            initialConfig = adbConfig,
            onDismiss = { showAdbDialog = false },
            onSave = { host, port ->
                AdbWifiInstaller.saveConfig(context, host, port)
                adbConfig = AdbConfig(host.trim(), port)
                showAdbDialog = false
            },
            onClear = {
                AdbWifiInstaller.clearConfig(context)
                adbConfig = AdbConfig()
                showAdbDialog = false
            },
        )
    }

    if (showGuide) {
        AlertDialog(
            onDismissRequest = { showGuide = false },
            containerColor = MaterialTheme.colorScheme.surface,
            title = {
                Text(
                    text = stringResource(R.string.guide_title),
                    color = MaterialTheme.colorScheme.primary,
                    fontWeight = FontWeight.Bold,
                )
            },
            text = {
                Text(
                    text = stringResource(R.string.guide_body),
                    color = MaterialTheme.colorScheme.onSurface,
                    fontSize = 13.sp,
                    lineHeight = 19.sp,
                )
            },
            confirmButton = {
                TextButton(onClick = { showGuide = false }) {
                    Text(stringResource(R.string.btn_close), color = MaterialTheme.colorScheme.primary)
                }
            },
        )
    }
}

@Composable
private fun AdbWifiDialog(
    initialConfig: AdbConfig,
    onDismiss: () -> Unit,
    onSave: (String, Int) -> Unit,
    onClear: () -> Unit,
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var hostInput by remember { mutableStateOf(initialConfig.host) }
    var portInput by remember { mutableStateOf(initialConfig.port.toString()) }
    var isTesting by remember { mutableStateOf(false) }
    var testMessage by remember { mutableStateOf<String?>(null) }
    var testOk by remember { mutableStateOf(false) }

    val testingText = stringResource(R.string.adb_testing)
    val invalidText = stringResource(R.string.adb_err_invalid)

    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = MaterialTheme.colorScheme.surface,
        title = {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                Icon(Icons.Rounded.Wifi, contentDescription = null, tint = MaterialTheme.colorScheme.primary)
                Text(
                    text = stringResource(R.string.adb_title),
                    color = MaterialTheme.colorScheme.primary,
                    fontWeight = FontWeight.Bold,
                )
            }
        },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = hostInput,
                        onValueChange = { hostInput = it },
                        label = { Text(stringResource(R.string.adb_host_label), fontSize = 12.sp) },
                        placeholder = { Text(stringResource(R.string.adb_host_placeholder), fontSize = 12.sp) },
                        singleLine = true,
                        modifier = Modifier.weight(1.8f),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Uri),
                    )
                    OutlinedTextField(
                        value = portInput,
                        onValueChange = { portInput = it.filter { ch -> ch.isDigit() }.take(5) },
                        label = { Text(stringResource(R.string.adb_port_label), fontSize = 12.sp) },
                        singleLine = true,
                        modifier = Modifier.weight(1f),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                    )
                }

                if (testMessage != null) {
                    Text(
                        text = testMessage.orEmpty(),
                        fontSize = 12.sp,
                        lineHeight = 16.sp,
                        color = if (testOk) Color(0xFF34D399) else Color(0xFFFCA5A5),
                    )
                }

                Text(
                    text = stringResource(R.string.adb_note),
                    fontSize = 11.sp,
                    lineHeight = 15.sp,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        },
        confirmButton = {
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                TextButton(
                    enabled = !isTesting,
                    onClick = {
                        val port = portInput.toIntOrNull() ?: -1
                        if (hostInput.isBlank() || port !in 1..65535) {
                            testOk = false
                            testMessage = invalidText
                            return@TextButton
                        }
                        scope.launch {
                            isTesting = true
                            testOk = false
                            testMessage = testingText
                            val res = AdbWifiInstaller.testConnection(context, hostInput, port)
                            when (res) {
                                is AdbResult.Success -> {
                                    testOk = true
                                    testMessage = res.message
                                }
                                is AdbResult.Error -> {
                                    testOk = false
                                    testMessage = res.message
                                }
                            }
                            isTesting = false
                        }
                    },
                ) {
                    if (isTesting) {
                        CircularProgressIndicator(modifier = Modifier.size(14.dp), strokeWidth = 2.dp)
                    } else {
                        Text(stringResource(R.string.adb_btn_test))
                    }
                }
                Button(
                    enabled = !isTesting,
                    onClick = {
                        val port = portInput.toIntOrNull() ?: -1
                        if (hostInput.isBlank() || port !in 1..65535) {
                            testOk = false
                            testMessage = invalidText
                            return@Button
                        }
                        onSave(hostInput, port)
                    },
                ) {
                    Text(stringResource(R.string.adb_btn_save))
                }
            }
        },
        dismissButton = {
            if (initialConfig.isConfigured) {
                TextButton(onClick = onClear) {
                    Text(stringResource(R.string.adb_btn_clear), color = Color(0xFFFCA5A5))
                }
            } else {
                TextButton(onClick = onDismiss) {
                    Text(stringResource(R.string.btn_close))
                }
            }
        },
    )
}

@Composable
private fun FaceGalleryCard(
    item: MobileFaceItem,
    adbEnabled: Boolean,
    isBusy: Boolean,
    busyText: String?,
    onInstallClick: () -> Unit,
    onSendClick: () -> Unit,
) {
    val context = LocalContext.current
    val previewRes = previewDrawableFor(item.id)
    var remoteBitmap by remember(item.id, item.previewUrl) { mutableStateOf<Bitmap?>(null) }
    var showZoomDialog by remember { mutableStateOf(false) }
    LaunchedEffect(item.id, item.previewUrl, previewRes) {
        if (previewRes == 0 && item.id.isNotBlank()) {
            val url = item.previewUrl.ifBlank {
                "$RAW_REPO_BASE/${item.id}/src/main/res/drawable-nodpi/preview.png"
            }
            remoteBitmap = loadOrFetchPreviewBitmap(context, item.id, url)
        }
    }
    Card(
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        shape = RoundedCornerShape(20.dp),
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(
            modifier = Modifier.padding(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Box(
                modifier = Modifier
                    .fillMaxWidth(0.82f)
                    .aspectRatio(1f)
                    .clip(CircleShape)
                    .background(Color.Black)
                    .clickable { showZoomDialog = true },
                contentAlignment = Alignment.Center,
            ) {
                when {
                    previewRes != 0 -> {
                        Image(
                            painter = painterResource(previewRes),
                            contentDescription = item.name,
                            contentScale = ContentScale.Crop,
                            modifier = Modifier.fillMaxSize(),
                        )
                    }
                    remoteBitmap != null -> {
                        Image(
                            bitmap = remoteBitmap!!.asImageBitmap(),
                            contentDescription = item.name,
                            contentScale = ContentScale.Crop,
                            modifier = Modifier.fillMaxSize(),
                        )
                    }
                    else -> {
                        Icon(
                            imageVector = Icons.Rounded.Watch,
                            contentDescription = item.name,
                            tint = MaterialTheme.colorScheme.primary,
                            modifier = Modifier.size(44.dp),
                        )
                    }
                }
            }
            Spacer(Modifier.height(10.dp))
            Text(
                text = item.name,
                fontWeight = FontWeight.SemiBold,
                fontSize = 15.sp,
                color = MaterialTheme.colorScheme.onSurface,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Text(
                text = item.subtitle,
                fontSize = 11.sp,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
            Spacer(Modifier.height(10.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(6.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Button(
                    onClick = if (adbEnabled) onInstallClick else onSendClick,
                    enabled = !isBusy,
                    modifier = Modifier.weight(1f),
                    shape = RoundedCornerShape(12.dp),
                    contentPadding = PaddingValues(vertical = 8.dp, horizontal = 6.dp),
                ) {
                    if (isBusy) {
                        CircularProgressIndicator(
                            modifier = Modifier.size(14.dp),
                            strokeWidth = 2.dp,
                            color = MaterialTheme.colorScheme.onPrimary,
                        )
                        if (!busyText.isNullOrEmpty()) {
                            Spacer(Modifier.width(4.dp))
                            Text(busyText, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    } else {
                        Icon(
                            imageVector = if (adbEnabled) Icons.Rounded.Wifi else Icons.Rounded.Download,
                            contentDescription = null,
                            modifier = Modifier.size(14.dp),
                        )
                        Spacer(Modifier.width(4.dp))
                        Text(
                            text = stringResource(if (adbEnabled) R.string.btn_install_adb else R.string.btn_send_apk),
                            fontSize = 11.sp,
                            maxLines = 1,
                        )
                    }
                }
                FilledTonalIconButton(
                    onClick = if (adbEnabled) onSendClick else onInstallClick,
                    enabled = !isBusy,
                    modifier = Modifier.size(36.dp),
                    shape = RoundedCornerShape(12.dp),
                    colors = IconButtonDefaults.filledTonalIconButtonColors(
                        containerColor = Color(0xFF232936),
                        contentColor = MaterialTheme.colorScheme.primary,
                    ),
                ) {
                    Icon(
                        imageVector = if (adbEnabled) Icons.Rounded.Share else Icons.Rounded.Wifi,
                        contentDescription = stringResource(if (adbEnabled) R.string.btn_send_apk else R.string.adb_title),
                        modifier = Modifier.size(16.dp),
                    )
                }
            }
        }
    }
    if (showZoomDialog) {
        AlertDialog(
            onDismissRequest = { showZoomDialog = false },
            containerColor = Color(0xFF141821),
            title = {
                Text(
                    text = item.name,
                    color = MaterialTheme.colorScheme.onSurface,
                    fontWeight = FontWeight.SemiBold,
                )
            },
            text = {
                Column(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Box(
                        modifier = Modifier
                            .size(224.dp)
                            .clip(CircleShape)
                            .background(Color.Black),
                        contentAlignment = Alignment.Center,
                    ) {
                        when {
                            previewRes != 0 -> Image(
                                painter = painterResource(previewRes),
                                contentDescription = item.name,
                                contentScale = ContentScale.Crop,
                                modifier = Modifier.fillMaxSize(),
                            )
                            remoteBitmap != null -> Image(
                                bitmap = remoteBitmap!!.asImageBitmap(),
                                contentDescription = item.name,
                                contentScale = ContentScale.Crop,
                                modifier = Modifier.fillMaxSize(),
                            )
                            else -> Icon(
                                imageVector = Icons.Rounded.Watch,
                                contentDescription = item.name,
                                tint = MaterialTheme.colorScheme.primary,
                                modifier = Modifier.size(64.dp),
                            )
                        }
                    }
                    Spacer(Modifier.height(12.dp))
                    Text(
                        text = item.subtitle,
                        fontSize = 13.sp,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
            },
            dismissButton = {
                TextButton(onClick = { showZoomDialog = false }) {
                    Text(stringResource(android.R.string.cancel))
                }
            },
            confirmButton = {
                Button(
                    onClick = {
                        showZoomDialog = false
                        if (adbEnabled) onInstallClick() else onSendClick()
                    },
                    enabled = !isBusy,
                ) {
                    Text(stringResource(if (adbEnabled) R.string.btn_install_adb else R.string.btn_send_apk))
                }
            },
        )
    }
}

private fun previewDrawableFor(id: String): Int = when (id) {
    "ticbig" -> R.drawable.preview_ticbig
    "ticstack" -> R.drawable.preview_ticstack
    "ticmachu" -> R.drawable.preview_ticmachu
    "ticatlas" -> R.drawable.preview_ticatlas
    "ticchrono" -> R.drawable.preview_ticchrono
    "ticorbit" -> R.drawable.preview_ticorbit
    "ticroyal" -> R.drawable.preview_ticroyal
    "ticsplit" -> R.drawable.preview_ticsplit
    "ticultra" -> R.drawable.preview_ticultra
    "ticclassic" -> R.drawable.preview_ticclassic
    "ticmahogany" -> R.drawable.preview_ticmahogany
    "ticfield" -> R.drawable.preview_ticfield
    "ticstreet" -> R.drawable.preview_ticstreet
    "ticdune" -> R.drawable.preview_ticdune
    "ticmisti" -> R.drawable.preview_ticmisti
    "tictrail" -> R.drawable.preview_tictrail
    "ticdual" -> R.drawable.preview_ticdual
    "ticpop" -> R.drawable.preview_ticpop
    "ticforge" -> R.drawable.preview_ticforge
    "ticendless" -> R.drawable.preview_ticendless
    "ticprism" -> R.drawable.preview_ticprism
    "ticbig2" -> R.drawable.preview_ticbig2
    "ticbold" -> R.drawable.preview_ticbold
    "ticdisc" -> R.drawable.preview_ticdisc
    "ticapex" -> R.drawable.preview_ticapex
    else -> 0
}

private suspend fun fetchCatalog(): List<MobileFaceItem>? = withContext(Dispatchers.IO) {
    var conn: HttpURLConnection? = null
    try {
        conn = (URL(CATALOG_URL).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = 8_000
            readTimeout = 8_000
        }
        if (conn.responseCode !in 200..299) return@withContext null
        val body = BufferedReader(InputStreamReader(conn.inputStream, Charsets.UTF_8)).use { it.readText() }
        val arr = JSONObject(body).optJSONArray("faces") ?: return@withContext null
        buildList {
            for (i in 0 until arr.length()) {
                val obj = arr.optJSONObject(i) ?: continue
                val id = obj.optString("id")
                add(
                    MobileFaceItem(
                        id = id,
                        packageName = obj.optString("packageName"),
                        name = obj.optString("name"),
                        subtitle = obj.optString("subtitle"),
                        apkUrl = obj.optString("apkUrl"),
                        previewUrl = obj.optString("previewUrl").ifBlank {
                            if (id.isNotBlank()) "$RAW_REPO_BASE/$id/src/main/res/drawable-nodpi/preview.png" else ""
                        },
                    )
                )
            }
        }
    } catch (_: Exception) {
        null
    } finally {
        conn?.disconnect()
    }
}

private suspend fun loadOrFetchPreviewBitmap(
    context: Context,
    faceId: String,
    previewUrl: String,
): Bitmap? = withContext(Dispatchers.IO) {
    val safeId = faceId.replace(Regex("[^a-zA-Z0-9_-]"), "")
    if (safeId.isBlank()) return@withContext null
    val cacheDir = File(context.cacheDir, "previews").apply { mkdirs() }
    val cacheFile = File(cacheDir, "$safeId.png")
    if (cacheFile.exists() && cacheFile.length() > 0L) {
        BitmapFactory.decodeFile(cacheFile.absolutePath)?.let { return@withContext it }
    }
    var conn: HttpURLConnection? = null
    try {
        conn = (URL(previewUrl).openConnection() as HttpURLConnection).apply {
            requestMethod = "GET"
            connectTimeout = 8_000
            readTimeout = 10_000
            instanceFollowRedirects = true
        }
        if (conn.responseCode !in 200..299) return@withContext null
        val bytes = conn.inputStream.use { it.readBytes() }
        val bmp = BitmapFactory.decodeByteArray(bytes, 0, bytes.size) ?: return@withContext null
        cacheFile.writeBytes(bytes)
        bmp
    } catch (_: Exception) {
        null
    } finally {
        conn?.disconnect()
    }
}

private suspend fun downloadApkToCache(
    context: Context,
    fileName: String,
    apkUrl: String,
): File? = withContext(Dispatchers.IO) {
    var conn: HttpURLConnection? = null
    try {
        val dir = File(context.cacheDir, "apks").apply { mkdirs() }
        val outFile = File(dir, fileName)
        conn = (URL(apkUrl).openConnection() as HttpURLConnection).apply {
            instanceFollowRedirects = true
            connectTimeout = 15_000
            readTimeout = 30_000
        }
        if (conn.responseCode !in 200..299) return@withContext null
        conn.inputStream.use { input ->
            outFile.outputStream().use { output -> input.copyTo(output) }
        }
        if (outFile.length() > 1000) outFile else null
    } catch (_: Exception) {
        null
    } finally {
        conn?.disconnect()
    }
}

private suspend fun saveApkToDownloads(
    context: Context,
    fileName: String,
    sourceFile: File,
): Boolean = withContext(Dispatchers.IO) {
    try {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val resolver = context.contentResolver
            val relativePath = Environment.DIRECTORY_DOWNLOADS + "/TicFaces/"
            // Remove existing entry with same display name in Downloads/TicFaces to avoid duplicates
            resolver.delete(
                MediaStore.Downloads.EXTERNAL_CONTENT_URI,
                "${MediaStore.Downloads.DISPLAY_NAME} = ? AND ${MediaStore.Downloads.RELATIVE_PATH} = ?",
                arrayOf(fileName, relativePath),
            )
            val values = ContentValues().apply {
                put(MediaStore.Downloads.DISPLAY_NAME, fileName)
                put(MediaStore.Downloads.MIME_TYPE, "application/vnd.android.package-archive")
                put(MediaStore.Downloads.RELATIVE_PATH, relativePath)
                put(MediaStore.Downloads.IS_PENDING, 1)
            }
            val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values) ?: return@withContext false
            resolver.openOutputStream(uri)?.use { output ->
                sourceFile.inputStream().use { input -> input.copyTo(output) }
            } ?: return@withContext false
            values.clear()
            values.put(MediaStore.Downloads.IS_PENDING, 0)
            resolver.update(uri, values, null, null)
            true
        } else {
            val dir = File(
                Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),
                "TicFaces",
            ).apply { mkdirs() }
            val dest = File(dir, fileName)
            sourceFile.copyTo(dest, overwrite = true)
            true
        }
    } catch (_: Exception) {
        false
    }
}

private fun shareApk(context: Context, file: File, chooserTitle: String) {
    val uri = FileProvider.getUriForFile(
        context,
        "${context.packageName}.fileprovider",
        file,
    )
    val intent = Intent(Intent.ACTION_SEND).apply {
        type = "*/*"
        putExtra(Intent.EXTRA_STREAM, uri)
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
    }
    context.startActivity(Intent.createChooser(intent, chooserTitle))
}
