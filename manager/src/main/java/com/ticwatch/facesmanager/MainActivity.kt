package com.ticwatch.facesmanager

import android.app.WallpaperManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.os.Bundle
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
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.CheckCircle
import androidx.compose.material.icons.rounded.Close
import androidx.compose.material.icons.rounded.Refresh
import androidx.compose.material.icons.rounded.Style
import androidx.compose.material.icons.rounded.Watch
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
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.wear.compose.foundation.lazy.AutoCenteringParams
import androidx.wear.compose.foundation.lazy.ScalingLazyColumn
import androidx.wear.compose.foundation.lazy.items
import androidx.wear.compose.foundation.lazy.rememberScalingLazyListState
import androidx.wear.compose.material.CircularProgressIndicator
import androidx.wear.compose.material.Icon
import androidx.wear.compose.material.MaterialTheme
import androidx.wear.compose.material.PositionIndicator
import androidx.wear.compose.material.Scaffold
import androidx.wear.compose.material.Text
import androidx.wear.compose.material.TimeText
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.BufferedReader
import java.io.File
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL

data class FaceCatalogItem(
    val id: String,
    val packageName: String,
    val name: String,
    val subtitle: String,
    val installed: Boolean,
    val previewUrl: String = "",
)

private const val RAW_REPO_BASE = "https://raw.githubusercontent.com/cruizgaray/TicFaces/main"
private const val CATALOG_URL = "$RAW_REPO_BASE/catalog.json"

private val DEFAULT_CATALOG = listOf(
    FaceCatalogItem("ticbig", "com.ticwatch.ticbig", "TicBig", "Editorial +50% · 6 colores", false),
    FaceCatalogItem("ticstack", "com.ticwatch.ticstack", "TicStack", "AMOLED apilada · Sandstone", false),
    FaceCatalogItem("ticmachu", "com.ticwatch.ticmachu", "TicMachu", "Machu Picchu real · 5 colores", false),
    FaceCatalogItem("ticatlas", "com.ticwatch.ticatlas", "TicAtlas", "Topográfica · Billetera", false),
    FaceCatalogItem("ticchrono", "com.ticwatch.ticchrono", "TicChrono", "Analógica Bauhaus · 6 colores", false),
    FaceCatalogItem("ticorbit", "com.ticwatch.ticorbit", "TicOrbit", "Anillos orbitales AMOLED", false),
    FaceCatalogItem("ticroyal", "com.ticwatch.ticroyal", "TicRoyal", "Cronógrafo oro/obsidiana", false),
    FaceCatalogItem("ticsplit", "com.ticwatch.ticsplit", "TicSplit", "Panel dividido · Naranja", false),
    FaceCatalogItem("ticultra", "com.ticwatch.ticultra", "TicUltra", "Híbrida táctica · Naranja", false),
    FaceCatalogItem("ticclassic", "com.ticwatch.ticclassic", "TicClassic", "Sunburst · 8 pasteles", false),
    FaceCatalogItem("ticmahogany", "com.ticwatch.ticmahogany", "TicMahogany", "Caoba cálida · 5 comp.", false),
    FaceCatalogItem("ticfield", "com.ticwatch.ticfield", "TicField", "Táctica analógica · 3 esferas", false),
    FaceCatalogItem("ticstreet", "com.ticwatch.ticstreet", "TicStreet", "Industrial crema · Arcos", false),
    FaceCatalogItem("ticdune", "com.ticwatch.ticdune", "TicDune", "Desierto sandstone · Pastel", false),
    FaceCatalogItem("ticmisti", "com.ticwatch.ticmisti", "TicMisti", "El Misti Arequipa · XL", false),
    FaceCatalogItem("tictrail", "com.ticwatch.tictrail", "TicTrail", "Outdoor · Billetera · 8 colores", false),
    FaceCatalogItem("ticdual", "com.ticwatch.ticdual", "TicDual", "Híbrida bicolor B/N", false),
    FaceCatalogItem("ticpop", "com.ticwatch.ticpop", "TicPop", "Pop-Art CMY · Orbital", false),
    FaceCatalogItem("ticforge", "com.ticwatch.ticforge", "TicForge", "Grafito 3D · Neón giratorio", false),
    FaceCatalogItem("ticendless", "com.ticwatch.ticendless", "TicEndless", "Time never stops · Tourbillon", false),
    FaceCatalogItem("ticprism", "com.ticwatch.ticprism", "TicPrism", "2x2 multicolor · Arcoíris", false),
    FaceCatalogItem("ticbig2", "com.ticwatch.ticbig2", "TicBig2", "Ultra-alta · 6 fondos", false),
    FaceCatalogItem("ticbold", "com.ticwatch.ticbold", "TicBold", "Chunky inclinada · 7 colores", false),
    FaceCatalogItem("ticdisc", "com.ticwatch.ticdisc", "TicDisc", "Concéntrica minimalista", false),
    FaceCatalogItem("ticapex", "com.ticwatch.ticapex", "TicApex", "Táctica bronce · SEC vivo", false),
)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme {
                FacesCatalogScreen()
            }
        }
    }
}

@Composable
private fun FacesCatalogScreen() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val listState = rememberScalingLazyListState()

    var faces by remember { mutableStateOf(markInstalled(context.packageManager, DEFAULT_CATALOG)) }
    var isRefreshing by remember { mutableStateOf(false) }
    var statusText by remember { mutableStateOf("${faces.size} carátulas listas") }
    var selectedPreview by remember { mutableStateOf<FaceCatalogItem?>(null) }

    val refreshCatalog: () -> Unit = {
        scope.launch {
            isRefreshing = true
            val remote = fetchRemoteCatalog()
            if (remote != null && remote.isNotEmpty()) {
                faces = markInstalled(context.packageManager, remote)
                statusText = "GitHub (${faces.size})"
            } else {
                faces = markInstalled(context.packageManager, DEFAULT_CATALOG)
                statusText = "Sin red · local (${faces.size})"
            }
            isRefreshing = false
        }
    }

    LaunchedEffect(Unit) {
        faces = markInstalled(context.packageManager, faces)
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Black),
    ) {
        Scaffold(
            timeText = { TimeText() },
            positionIndicator = { PositionIndicator(scalingLazyListState = listState) },
            modifier = Modifier.fillMaxSize(),
        ) {
            ScalingLazyColumn(
                modifier = Modifier.fillMaxSize(),
                state = listState,
                contentPadding = PaddingValues(start = 10.dp, end = 10.dp, top = 30.dp, bottom = 38.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                autoCentering = AutoCenteringParams(itemIndex = 0),
            ) {
                item(key = "header") {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(
                            text = "TicFaces",
                            color = Color(0xFFD6C0A2),
                            fontSize = 15.sp,
                            fontWeight = FontWeight.SemiBold,
                        )
                        Text(
                            text = statusText,
                            color = Color(0xFF9AA0A6),
                            fontSize = 10.sp,
                        )
                    }
                }

                item(key = "open_picker") {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(26.dp))
                            .background(
                                Brush.horizontalGradient(
                                    listOf(Color(0xFF3A2F24), Color(0xFF1E3A2F))
                                )
                            )
                            .clickable { openWatchFacePicker(context) }
                            .padding(horizontal = 12.dp, vertical = 10.dp),
                        verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.Center,
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.Style,
                            contentDescription = null,
                            tint = Color(0xFFF5ECE0),
                            modifier = Modifier.size(18.dp),
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = "Abrir selector de esferas",
                            color = Color(0xFFF5ECE0),
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Medium,
                        )
                    }
                }

                items(items = faces, key = { it.id }) { item ->
                    FaceCard(
                        item = item,
                        onClick = { selectedPreview = item },
                    )
                }

                item(key = "refresh") {
                    Row(
                        modifier = Modifier
                            .clip(CircleShape)
                            .background(Color(0xFF1F242D))
                            .clickable { if (!isRefreshing) refreshCatalog() }
                            .padding(horizontal = 14.dp, vertical = 8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        if (isRefreshing) {
                            CircularProgressIndicator(
                                modifier = Modifier.size(15.dp),
                                strokeWidth = 2.dp,
                                indicatorColor = Color(0xFFD6C0A2),
                            )
                        } else {
                            Icon(
                                imageVector = Icons.Rounded.Refresh,
                                contentDescription = "Actualizar",
                                tint = Color(0xFFD6C0A2),
                                modifier = Modifier.size(16.dp),
                            )
                        }
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(
                            text = "Actualizar GitHub",
                            color = Color.White,
                            fontSize = 11.sp,
                        )
                    }
                }
            }
        }

        selectedPreview?.let { previewItem ->
            FullPreviewOverlay(
                item = previewItem,
                onDismiss = { selectedPreview = null },
                onPickFace = {
                    selectedPreview = null
                    openWatchFacePicker(context)
                },
            )
        }
    }
}

@Composable
private fun FacePreviewImage(
    item: FaceCatalogItem,
    modifier: Modifier = Modifier,
) {
    val context = LocalContext.current
    val localRes = previewDrawableFor(item.id)
    var remoteBitmap by remember(item.id, item.previewUrl) { mutableStateOf<Bitmap?>(null) }

    LaunchedEffect(item.id, item.previewUrl, localRes) {
        if (localRes == 0 && item.id.isNotBlank()) {
            val url = item.previewUrl.ifBlank {
                "$RAW_REPO_BASE/${item.id}/src/main/res/drawable-nodpi/preview.png"
            }
            remoteBitmap = loadOrFetchPreviewBitmap(context, item.id, url)
        }
    }

    Box(
        modifier = modifier
            .clip(CircleShape)
            .background(Color(0xFF0A0C10)),
        contentAlignment = Alignment.Center,
    ) {
        when {
            localRes != 0 -> {
                Image(
                    painter = painterResource(localRes),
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
                    tint = Color(0xFFD6C0A2),
                    modifier = Modifier.size(20.dp),
                )
            }
        }
    }
}

@Composable
private fun FaceCard(
    item: FaceCatalogItem,
    onClick: () -> Unit,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(24.dp))
            .background(Color(0xFF181B22))
            .clickable(onClick = onClick)
            .padding(horizontal = 8.dp, vertical = 7.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        FacePreviewImage(
            item = item,
            modifier = Modifier.size(44.dp),
        )
        Spacer(modifier = Modifier.width(9.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = item.name,
                color = Color.White,
                fontSize = 13.sp,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
            )
            Text(
                text = item.subtitle,
                color = Color(0xFF9AA0A6),
                fontSize = 10.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis,
            )
        }
        if (item.installed) {
            Icon(
                imageVector = Icons.Rounded.CheckCircle,
                contentDescription = "Instalada",
                tint = Color(0xFF34D399),
                modifier = Modifier.size(16.dp),
            )
        }
    }
}

@Composable
private fun FullPreviewOverlay(
    item: FaceCatalogItem,
    onDismiss: () -> Unit,
    onPickFace: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Color(0xF5000000))
            .clickable(onClick = onDismiss)
            .padding(horizontal = 14.dp, vertical = 12.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center,
    ) {
        FacePreviewImage(
            item = item,
            modifier = Modifier.size(106.dp),
        )
        Spacer(modifier = Modifier.height(6.dp))
        Text(
            text = item.name,
            color = Color.White,
            fontSize = 14.sp,
            fontWeight = FontWeight.SemiBold,
            textAlign = TextAlign.Center,
            maxLines = 1,
        )
        Text(
            text = if (item.installed) "Instalada" else "No instalada",
            color = if (item.installed) Color(0xFF34D399) else Color(0xFF9AA0A6),
            fontSize = 10.sp,
        )
        Spacer(modifier = Modifier.height(8.dp))
        Row(
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Box(
                modifier = Modifier
                    .size(34.dp)
                    .clip(CircleShape)
                    .background(Color(0xFF262A34))
                    .clickable(onClick = onDismiss),
                contentAlignment = Alignment.Center,
            ) {
                Icon(
                    imageVector = Icons.Rounded.Close,
                    contentDescription = "Cerrar",
                    tint = Color.White,
                    modifier = Modifier.size(17.dp),
                )
            }
            Row(
                modifier = Modifier
                    .clip(RoundedCornerShape(20.dp))
                    .background(Color(0xFFD6C0A2))
                    .clickable(onClick = onPickFace)
                    .padding(horizontal = 12.dp, vertical = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Icon(
                    imageVector = Icons.Rounded.Style,
                    contentDescription = null,
                    tint = Color(0xFF1A1510),
                    modifier = Modifier.size(14.dp),
                )
                Spacer(modifier = Modifier.width(5.dp))
                Text(
                    text = "Elegir",
                    color = Color(0xFF1A1510),
                    fontSize = 11.sp,
                    fontWeight = FontWeight.SemiBold,
                )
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

private fun markInstalled(pm: PackageManager, list: List<FaceCatalogItem>): List<FaceCatalogItem> {
    return list.map { item ->
        val isInstalled = runCatching {
            pm.getPackageInfo(item.packageName, 0)
            true
        }.getOrDefault(false)
        item.copy(installed = isInstalled)
    }
}

private fun openWatchFacePicker(context: Context) {
    val intent = Intent(WallpaperManager.ACTION_CHANGE_LIVE_WALLPAPER).apply {
        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
    val ok = runCatching { context.startActivity(intent); true }.getOrDefault(false)
    if (!ok) {
        runCatching {
            context.startActivity(
                Intent(Intent.ACTION_SET_WALLPAPER).apply {
                    addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                }
            )
        }
    }
}

private suspend fun fetchRemoteCatalog(): List<FaceCatalogItem>? = withContext(Dispatchers.IO) {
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
                    FaceCatalogItem(
                        id = id,
                        packageName = obj.optString("packageName"),
                        name = obj.optString("name"),
                        subtitle = obj.optString("subtitle"),
                        installed = false,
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
