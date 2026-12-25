package com.ticwatch.facesmanager

import android.app.WallpaperManager
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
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
import androidx.compose.material.icons.rounded.DonutLarge
import androidx.compose.material.icons.rounded.Landscape
import androidx.compose.material.icons.rounded.Refresh
import androidx.compose.material.icons.rounded.Schedule
import androidx.compose.material.icons.rounded.Speed
import androidx.compose.material.icons.rounded.Style
import androidx.compose.material.icons.rounded.Watch
import androidx.compose.material.icons.rounded.Terrain
import androidx.compose.material.icons.rounded.ViewAgenda
import androidx.compose.material.icons.rounded.ViewSidebar
import androidx.compose.material.icons.rounded.WatchLater
import androidx.compose.material.icons.rounded.WorkspacePremium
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
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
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
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.URL

data class FaceCatalogItem(
    val id: String,
    val packageName: String,
    val name: String,
    val subtitle: String,
    val installed: Boolean,
)

private val DEFAULT_CATALOG = listOf(
    FaceCatalogItem(
        id = "ticbig",
        packageName = "com.ticwatch.ticbig",
        name = "TicBig W6",
        subtitle = "Hora alta · 6 colores · 2 comp.",
        installed = false,
    ),
    FaceCatalogItem(
        id = "ticstack",
        packageName = "com.ticwatch.ticstack",
        name = "TicStack W6",
        subtitle = "AMOLED apilada · Sandstone/Verde",
        installed = false,
    ),
    FaceCatalogItem(
        id = "ticmachu",
        packageName = "com.ticwatch.ticmachu",
        name = "TicMachu W6",
        subtitle = "Machu Picchu · 5 colores · 2 comp.",
        installed = false,
    ),
    FaceCatalogItem(
        id = "ticatlas",
        packageName = "com.ticwatch.ticatlas",
        name = "TicAtlas W6",
        subtitle = "Topográfica · Billetera · 6 colores",
        installed = false,
    ),
    FaceCatalogItem(
        id = "ticchrono",
        packageName = "com.ticwatch.ticchrono",
        name = "TicChrono W6",
        subtitle = "Analógica Bauhaus · 6 colores",
        installed = false,
    ),
    FaceCatalogItem(
        id = "ticorbit",
        packageName = "com.ticwatch.ticorbit",
        name = "TicOrbit W6",
        subtitle = "Anillos orbitales AMOLED · 6 colores",
        installed = false,
    ),
    FaceCatalogItem(
        id = "ticroyal",
        packageName = "com.ticwatch.ticroyal",
        name = "TicRoyal W6",
        subtitle = "Cronógrafo oro/obsidiana · 6 colores",
        installed = false,
    ),
    FaceCatalogItem(
        id = "ticsplit",
        packageName = "com.ticwatch.ticsplit",
        name = "TicSplit W6",
        subtitle = "Panel dividido · Naranja/Bronce · 3 comp.",
        installed = false,
    ),
    FaceCatalogItem(
        id = "ticultra",
        packageName = "com.ticwatch.ticultra",
        name = "TicUltra W6",
        subtitle = "Híbrida táctica · Naranja · 2 comp.",
        installed = false,
    ),
    FaceCatalogItem(
        id = "ticclassic",
        packageName = "com.ticwatch.ticclassic",
        name = "TicClassic W6",
        subtitle = "Clásica sunburst · 8 colores pastel",
        installed = false,
    ),
)

private const val CATALOG_URL =
    "https://raw.githubusercontent.com/cruizgaray/TicFaces/main/catalog.json"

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
    var statusText by remember { mutableStateOf("Catálogo local listo") }

    val refreshCatalog: () -> Unit = {
        scope.launch {
            isRefreshing = true
            val remote = fetchRemoteCatalog()
            if (remote != null && remote.isNotEmpty()) {
                faces = markInstalled(context.packageManager, remote)
                statusText = "Actualizado desde GitHub (${faces.size})"
            } else {
                faces = markInstalled(context.packageManager, DEFAULT_CATALOG)
                statusText = "Sin red · mostrando catálogo local"
            }
            isRefreshing = false
        }
    }

    LaunchedEffect(Unit) {
        faces = markInstalled(context.packageManager, faces)
    }

    Scaffold(
        timeText = { TimeText() },
        positionIndicator = { PositionIndicator(scalingLazyListState = listState) },
        modifier = Modifier
            .fillMaxSize()
            .background(Color.Black),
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
                        text = "TicFaces W6",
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
                    onClick = { openWatchFacePicker(context) },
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
}

@Composable
private fun FaceCard(
    item: FaceCatalogItem,
    onClick: () -> Unit,
) {
    val (icon, tint, bg) = when (item.id) {
        "ticbig" -> Triple(Icons.Rounded.Schedule, Color(0xFFB4C2FB), Color(0xFF232C5C))
        "ticstack" -> Triple(Icons.Rounded.ViewAgenda, Color(0xFFD6C0A2), Color(0xFF2B221A))
        "ticmachu" -> Triple(Icons.Rounded.Landscape, Color(0xFF6EE7B7), Color(0xFF143026))
        "ticatlas" -> Triple(Icons.Rounded.Terrain, Color(0xFFBAC4B2), Color(0xFF282D28))
        "ticchrono" -> Triple(Icons.Rounded.WatchLater, Color(0xFFD6C0A2), Color(0xFF26201A))
        "ticorbit" -> Triple(Icons.Rounded.DonutLarge, Color(0xFF34D399), Color(0xFF102A22))
        "ticroyal" -> Triple(Icons.Rounded.WorkspacePremium, Color(0xFFE2B66C), Color(0xFF2B2112))
        "ticsplit" -> Triple(Icons.Rounded.ViewSidebar, Color(0xFFFF7A26), Color(0xFF2B180E))
        "ticultra" -> Triple(Icons.Rounded.Speed, Color(0xFFFF6618), Color(0xFF2A140B))
        "ticclassic" -> Triple(Icons.Rounded.Watch, Color(0xFF6EE7B7), Color(0xFF1A3A2E))
        else -> Triple(Icons.Rounded.Style, Color(0xFFA8C7FA), Color(0xFF1D2636))
    }

    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(24.dp))
            .background(Color(0xFF181B22))
            .clickable(onClick = onClick)
            .padding(horizontal = 11.dp, vertical = 9.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Box(
            modifier = Modifier
                .size(36.dp)
                .clip(CircleShape)
                .background(bg),
            contentAlignment = Alignment.Center,
        ) {
            Icon(
                imageVector = icon,
                contentDescription = item.name,
                tint = tint,
                modifier = Modifier.size(19.dp),
            )
        }
        Spacer(modifier = Modifier.width(10.dp))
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
                modifier = Modifier.size(17.dp),
            )
        }
    }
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

private fun openWatchFacePicker(context: android.content.Context) {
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
                add(
                    FaceCatalogItem(
                        id = obj.optString("id"),
                        packageName = obj.optString("packageName"),
                        name = obj.optString("name"),
                        subtitle = obj.optString("subtitle"),
                        installed = false,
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
