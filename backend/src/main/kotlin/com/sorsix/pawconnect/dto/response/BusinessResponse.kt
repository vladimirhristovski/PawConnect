package com.sorsix.pawconnect.dto.response

import com.sorsix.pawconnect.common.requireId
import com.sorsix.pawconnect.domain.Business
import java.math.BigDecimal

data class BusinessResponse(
    val id: Long,
    val typeCode: String,
    val typeName: String,
    val name: String,
    val description: String?,
    val phone: String,
    val email: String?,
    val address: String,
    val municipalityCode: String,
    val municipalityName: String,
    val ownerUsername: String?,
    val statusCode: String,
    val statusName: String,
    val latitude: BigDecimal?,
    val longitude: BigDecimal?,
    val photos: List<BusinessPhotoResponse>,
) {
    companion object {
        fun from(business: Business): BusinessResponse =
            BusinessResponse(
                id = business.requireId(),
                typeCode = business.type.code,
                typeName = business.type.name,
                name = business.name,
                description = business.description,
                phone = business.phone,
                email = business.email,
                address = business.address,
                municipalityCode = business.municipality.code,
                municipalityName = business.municipality.name,
                ownerUsername = business.owner?.username,
                statusCode = business.status.code,
                statusName = business.status.name,
                latitude = business.latitude,
                longitude = business.longitude,
                photos = business.photos.map { BusinessPhotoResponse.from(it) }.sortedBy { it.displayOrder },
            )
    }
}
