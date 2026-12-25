package com.ticwatch.ticfacesmobile

import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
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
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Download
import androidx.compose.material.icons.rounded.Info
import androidx.compose.material.icons.rounded.Refresh
import androidx.compose.material.icons.rounded.Watch
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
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
)

private const val REPO_BASE = "https://github.com/cruizgaray/TicFaces/releases/download/v1.0.0"
private const val CATALOG_URL = "https://raw.githubusercontent.com/cruizgaray/TicFaces/main/catalog.json"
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
    var downloadingId by remember { mutableStateOf<String?>(null) }
    var showGuide by remember { mutableStateOf(false) }
    val localStatus = stringResource(R.string.status_local, faces.size)
    val offlineStatus = stringResource(R.string.status_offline)
    var statusText by remember { mutableStateOf(localStatus) }
    val downloadErr = stringResource(R.string.download_error)
    val chooserTitle = stringResource(R.string.share_chooser_title)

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
            downloadingId = id
            val file = downloadApkToCache(context, fileName, url)
            downloadingId = null
            if (file != null) {
                shareApk(context, file, chooserTitle)
            } else {
                Toast.makeText(context, downloadErr, Toast.LENGTH_LONG).show()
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
                            if (downloadingId == null) {
                                downloadAndShare("manager", "TicFaces-WatchManager.apk", MANAGER_APK_URL)
                            }
                        },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(14.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = Color(0xFF1F3B31),
                            contentColor = Color(0xFF6EE7B7),
                        ),
                    ) {
                        if (downloadingId == "manager") {
                            CircularProgressIndicator(
                                modifier = Modifier.size(14.dp),
                                strokeWidth = 2.dp,
                                color = Color(0xFF6EE7B7),
                            )
                        } else {
                            Icon(Icons.Rounded.Watch, contentDescription = null, modifier = Modifier.size(16.dp))
                        }
                        Spacer(Modifier.width(6.dp))
                        Text(stringResource(R.string.btn_watch_manager), maxLines = 1, fontSize = 12.sp)
                    }
                }
            }

            items(items = faces, key = { it.id }) { face ->
                FaceGalleryCard(
                    item = face,
                    isDownloading = downloadingId == face.id,
                    onSendClick = {
                        if (downloadingId == null) {
                            downloadAndShare(face.id, "${face.id}-release.apk", face.apkUrl)
                        }
                    },
                )
            }
        }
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
                    fontSize = 14.sp,
                    lineHeight = 20.sp,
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
private fun FaceGalleryCard(
    item: MobileFaceItem,
    isDownloading: Boolean,
    onSendClick: () -> Unit,
) {
    val previewRes = previewDrawableFor(item.id)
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
                    .background(Color.Black),
                contentAlignment = Alignment.Center,
            ) {
                if (previewRes != 0) {
                    Image(
                        painter = painterResource(previewRes),
                        contentDescription = item.name,
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize(),
                    )
                } else {
                    Icon(
                        imageVector = Icons.Rounded.Watch,
                        contentDescription = item.name,
                        tint = MaterialTheme.colorScheme.primary,
                        modifier = Modifier.size(44.dp),
                    )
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
            Button(
                onClick = onSendClick,
                enabled = !isDownloading,
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                contentPadding = PaddingValues(vertical = 8.dp),
            ) {
                if (isDownloading) {
                    CircularProgressIndicator(
                        modifier = Modifier.size(16.dp),
                        strokeWidth = 2.dp,
                        color = MaterialTheme.colorScheme.onPrimary,
                    )
                } else {
                    Icon(Icons.Rounded.Download, contentDescription = null, modifier = Modifier.size(16.dp))
                    Spacer(Modifier.width(6.dp))
                    Text(stringResource(R.string.btn_send_apk), fontSize = 12.sp)
                }
            }
        }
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
                add(
                    MobileFaceItem(
                        id = obj.optString("id"),
                        packageName = obj.optString("packageName"),
                        name = obj.optString("name"),
                        subtitle = obj.optString("subtitle"),
                        apkUrl = obj.optString("apkUrl"),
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

private fun shareApk(context: Context, file: File, chooserTitle: String) {
    val uri = FileProvider.getUriForFile(
        context,
        "${context.packageName}.fileprovider",
        file,
    )
    val intent = Intent(Intent.ACTION_SEND).apply {
        type = "application/vnd.android.package-archive"
        putExtra(Intent.EXTRA_STREAM, uri)
        addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
    }
    context.startActivity(Intent.createChooser(intent, chooserTitle))
}
