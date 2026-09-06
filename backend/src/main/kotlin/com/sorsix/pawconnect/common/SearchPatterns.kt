package com.sorsix.pawconnect.common

fun likePattern(query: String?): String? = query?.trim()?.takeIf { it.isNotEmpty() }?.let { "%${it.lowercase()}%" }
