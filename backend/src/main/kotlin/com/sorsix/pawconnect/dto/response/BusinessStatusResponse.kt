package com.sorsix.pawconnect.dto.response

import com.sorsix.pawconnect.domain.BusinessStatus

data class BusinessStatusResponse(
    val code: String,
    val name: String,
) {
    companion object {
        fun from(status: BusinessStatus) = BusinessStatusResponse(status.code, status.name)
    }
}
